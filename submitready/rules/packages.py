"""Package rules (B09-B12): launchers, installs and package sources."""
import re
import shlex

from ..core.engine import SRC_CHECKLIST, SRC_HOUSE, code_parts, found, rule
from ..core.evidence import Basis
from .readers import inferred_for, LOCKFILES, _run_text, run_sources

PACKAGE_SOURCE_FILES = (".npmrc", "bunfig.toml", "uv.toml", ".yarnrc", ".yarnrc.yml", "pip.conf",
                        ".pypirc", "pnpm-workspace.yaml")


LAUNCHER_RE = re.compile(r"(?:^|[;&|(]|\bexec\b|\$\s|[\"'])[ \t]*(npx|bunx|pnpm\s+dlx|yarn\s+dlx|uvx|pipx\s+run|uv\s+run)"
                         r"(?=[ \t])([^\n;&|`\"']*)", re.M)


LAUNCHER_LIST_RE = re.compile(r"\b(?:run|call|Popen|check_output|check_call|spawn|spawnSync|execFile|execFileSync|"
                              r"execa)\s*\(\s*\[\s*[\"'](npx|bunx|uvx)[\"']\s*,([^\]]*)")


INSTALL_RE = re.compile(r"\b(npm\s+(install|i|ci|add)|yarn\s+add|pnpm\s+(add|install)|bun\s+(add|install)"
                        r"|pip3?\s+install|python3?\s+-m\s+pip\s+install|uv\s+(add|pip\s+install)"
                        r"|brew\s+install|apt(-get)?\s+install|git\s+clone|cargo\s+install|go\s+install"
                        r"|gem\s+install|npm\s+config\s+set|pip\s+config\s+set)\b")


def _launcher_calls(text):
    for m in LAUNCHER_RE.finditer(text):
        try:
            tokens = shlex.split(m.group(2), posix=True)
        except ValueError:
            tokens = m.group(2).split()
        yield re.sub(r"\s+", " ", m.group(1)), tokens
    for m in LAUNCHER_LIST_RE.finditer(text):
        yield m.group(1), re.findall(r"[\"']([^\"']*)[\"']", m.group(2))


def _launcher_findings(text):
    """(launcher, package, problem) for each launcher call in text."""
    for launcher, tokens in _launcher_calls(text):
        if launcher == "uv run":
            if not any(t in ("--locked", "--frozen") for t in tokens):
                yield launcher, " ".join(tokens[:3]), "python-unpinned"
            else:
                yield launcher, " ".join(tokens[-1:]), "pinned"
            continue
        pkg = None
        skip_next = False
        for t in tokens:
            if skip_next:
                skip_next = False
                continue
            if t in ("-p", "--package", "--from", "--spec", "--python"):
                skip_next = True
                continue
            if t.startswith("-"):
                continue
            pkg = t
            break
        if pkg is None:
            continue
        if launcher in ("uvx", "pipx run"):
            yield launcher, pkg, "python-unpinned"
            continue
        name, _, version = pkg.rpartition("@") if pkg.count("@") > (1 if pkg.startswith("@") else 0) else (pkg, "", "")
        if version and re.fullmatch(r"\d+\.\d+\.\d+([\-+][0-9A-Za-z.\-]+)?", version):
            yield launcher, pkg, "pinned"
        else:
            yield launcher, pkg, "unpinned"


def _launcher_texts(ctx):
    out = list(run_sources(ctx))
    for rel in ctx.files:
        if rel.endswith(".md") and rel.startswith(("skills/", "commands/", "agents/")):
            text = ctx.text(rel)
            if text:
                out.append((rel, code_parts(text), "code"))
    return out


B09_FIX = ("Pin every package a launcher runs to an exact version, such as " + "npx" + " -y some-package@1.2.3. "
           "Start Python with " + "uv" + " run" + " --frozen and a committed uv.lock. Without Verified status, "
           "ship the code in the plugin instead.")


@rule("B09", "Can't confirm which code runs", "block", SRC_CHECKLIST, B09_FIX)
def launchers(ctx):
    for where, text, tag in _launcher_texts(ctx):
        body = _run_text(where, text)
        for launcher, pkg, problem in _launcher_findings(body):
            src = where.split(" (")[0]
            key = "%s:%s:%s:%s" % (problem, tag, launcher, pkg)
            if problem == "unpinned":
                yield found(key, "%s: %s %s is not pinned to an exact version" % (where, launcher, pkg), src,
                            basis=inferred_for(tag))
            elif problem == "python-unpinned":
                yield found(key, "Can't confirm which Python code runs: %s: %s %s" % (where, launcher, pkg), src,
                            basis=inferred_for(tag))
            elif ctx.options.verified:
                yield found(key, "Runs a pinned npx or uvx package: %s: %s %s" % (where, launcher, pkg), src, "hold",
                            basis=inferred_for(tag))
            else:
                yield found(key, "%s: %s %s is pinned, but the directory lets only Verified organizations run packages "
                            "from npm or PyPI" % (where, launcher, pkg), src, basis=Basis(SRC_CHECKLIST, "inferred"))


@rule("B10", "Installs code in a way the directory can't check", "refused", SRC_CHECKLIST,
      "Remove install, clone and package-config commands from hooks, scripts and !` lines. Ship the code in "
      "the plugin, or ask people in the README to install it themselves.")
def installs(ctx):
    for where, text, tag in run_sources(ctx):
        body = _run_text(where, text)
        for m in INSTALL_RE.finditer(body):
            command = re.sub(r"\s+", " ", m.group(0))
            # The checklist states this refusal for Verified organizations. Without the status it is our reading.
            basis = None if ctx.options.verified else Basis(SRC_CHECKLIST, "inferred", "medium")
            basis = inferred_for(tag, basis)
            yield found("install:%s:%s" % (tag, command), "%s runs %s" % (where, command), where.split(" (")[0],
                        basis=basis)
    for rel in ctx.files:
        if "node_modules/" in "/" + rel + "/" and not rel.startswith("."):
            if "package-lock.json" in ctx.files:
                yield found("node-modules", "node_modules is committed beside package-lock.json", "node_modules/", "block")
            break


@rule("B11", "Dependencies install from a lockfile", "hold", SRC_CHECKLIST,
      "Claude Code installs the packages in a root lockfile for every user. Bundle the code instead, or "
      "expect a reviewer to read the plugin.", applies=lambda ctx: ctx.exists("package.json"))
def lockfile_install(ctx):
    if "package.json" in ctx.files:
        for lock in LOCKFILES:
            if lock in ctx.files:
                yield found("lockfile", "package.json with %s at the plugin root" % lock, lock)


@rule("B12", "Install may use a custom registry or package source", "hold", SRC_CHECKLIST,
      "Remove the package-manager settings file; with a launcher it blocks the plugin.")
def package_source(ctx):
    has_launcher = any(True for w, t, _ in _launcher_texts(ctx) for _ in _launcher_findings(_run_text(w, t)))
    has_install = "package.json" in ctx.files and any(l in ctx.files for l in LOCKFILES)
    for rel in ctx.files:
        if rel.split("/")[-1] in PACKAGE_SOURCE_FILES:
            if has_launcher:
                yield found("package-source", "%s sets a package source beside a launcher" % rel, rel, "block")
            elif has_install:
                yield found("package-source", "%s sets a package source beside a package install" % rel, rel)
            else:
                yield found("package-source", "%s sets a package source" % rel, rel, "warning", basis=SRC_HOUSE)
