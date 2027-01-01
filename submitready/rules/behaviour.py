"""Behaviour rules for submitready: what a plugin runs, installs, sends and connects to.

Each rule says what the plugin directory checks, in our own words, with the
page it comes from. Read on 2026-12-31. Credentials are never printed in
full: findings show the first four characters and the length.
"""
import os
import posixpath
import re
import shlex

from ..core import configs
from ..core.engine import (SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VERIFIED_ISSUE, code_parts, found, mask,
                           rule)
from ..core.evidence import Basis
from ..core.redact import SECRET_PATTERNS, redact

SCRIPT_EXT = {".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".ps1",
              ".bat", ".cmd", ".php", ".go", ".rs", ".lua"}
SHELL_EXT = {".sh", ".bash", ".zsh"}
JS_EXT = {".js", ".mjs", ".cjs"}
PACKAGE_SOURCE_FILES = (".npmrc", "bunfig.toml", "uv.toml", ".yarnrc", ".yarnrc.yml", "pip.conf",
                        ".pypirc", "pnpm-workspace.yaml")
LOCKFILES = ("package-lock.json", "npm-shrinkwrap.json", "bun.lock", "bun.lockb")
# A launcher counts where a command starts: at the start of a line (after an optional "$ " prompt),
# after ; & | ( or exec, or at the start of a quoted string.
LAUNCHER_RE = re.compile(r"(?:^|[;&|(]|\bexec\b|\$\s|[\"'])[ \t]*(npx|bunx|pnpm\s+dlx|yarn\s+dlx|uvx|pipx\s+run|uv\s+run)"
                         r"(?=[ \t])([^\n;&|`\"']*)", re.M)
# The list form used by subprocess calls: ["npx", "-y", "pkg@1.2.3"].
LAUNCHER_LIST_RE = re.compile(r"\b(?:run|call|Popen|check_output|check_call|spawn|spawnSync|execFile|execFileSync|"
                              r"execa)\s*\(\s*\[\s*[\"'](npx|bunx|uvx)[\"']\s*,([^\]]*)")
INLINE_PROGRAM_RE = re.compile(r"\b(python3?|node|bash|sh|zsh|perl|ruby|deno|bun)\s+(-c|-e|--eval)\b")
INSTALL_RE = re.compile(r"\b(npm\s+(install|i|ci|add)|yarn\s+add|pnpm\s+(add|install)|bun\s+(add|install)"
                        r"|pip3?\s+install|python3?\s+-m\s+pip\s+install|uv\s+(add|pip\s+install)"
                        r"|brew\s+install|apt(-get)?\s+install|git\s+clone|cargo\s+install|go\s+install"
                        r"|gem\s+install|npm\s+config\s+set|pip\s+config\s+set)\b")
PY_NETWORK = (
    re.compile(r"^\s*(import|from)\s+(urllib\.request|urllib3|http\.client|requests|httpx|aiohttp|socket|"
               r"ftplib|smtplib|websocket|websockets)\b", re.M),
    re.compile(r"\burllib\.request\.\w|\burlopen\s*\("),
)
JS_NETWORK = (
    re.compile(r"(?<![\w.])fetch\s*\(|\bXMLHttpRequest\b|\bnew\s+WebSocket\b|\bhttps?\.(request|get)\s*\("),
    re.compile(r"require\(\s*['\"](https?|net|axios|node-fetch|undici)['\"]\s*\)|from\s+['\"](axios|node-fetch|undici)['\"]"),
)
SHELL_NETWORK = (
    re.compile(r"(^|[;|&(]|\$\()\s*(curl|wget|nc|ncat|Invoke-WebRequest|Invoke-RestMethod|iwr|irm)\s", re.M),
)
NETWORK_BY_EXT = {".py": PY_NETWORK, ".js": JS_NETWORK, ".mjs": JS_NETWORK, ".cjs": JS_NETWORK,
                  ".ts": JS_NETWORK, ".sh": SHELL_NETWORK, ".bash": SHELL_NETWORK, ".zsh": SHELL_NETWORK,
                  ".ps1": SHELL_NETWORK, ".bat": SHELL_NETWORK, ".cmd": SHELL_NETWORK}
NETWORK_WORDS = re.compile(r"\b(network|internet|online|fetch(es|ed)?|download(s|ed)?|upload(s|ed)?|"
                           r"sends?|http|https|api|connects?|web|server|url)\b", re.I)
# Published example values, such as the access key in AWS's own documentation.
KNOWN_EXAMPLES = re.compile(r"EXAMPLE|0{8,}|1234567890abcdef", re.I)
GENERIC_SECRET = re.compile(r"(?i)\b(api[_-]?key|secret|token|passwd|password|auth)\b[\"']?\s*[:=]\s*[\"']([^\"'\s]{16,})[\"']")
PLACEHOLDER = re.compile(r"(?i)\$\{|\$[A-Z_]|<|your|example|xxx|\*\*\*|changeme|placeholder|dummy|fake|test|sample|redacted")
ENV_SECRET = re.compile(r"\$\{?([A-Z][A-Z0-9_]*(TOKEN|KEY|SECRET|PASSWORD|PASSWD|PAT|CREDENTIALS?))\}?")
SENDING = re.compile(r"(?i)\b(curl|wget|authorization|bearer|headers?|fetch|requests\.|httpx|urlopen|Invoke-RestMethod)\b")
SECRET_HEADERS = re.compile(r"(?i)^(authorization|proxy-authorization|x-api-key|api-key|apikey|x-auth-token|x-token|cookie)$")
ALLOWED_VARS = re.compile(r"^\$\{(CLAUDE_PLUGIN_ROOT|user_config\.[A-Za-z0-9_]+)\}$")


# ---------------------------------------------------------------- readers

def _json_paths(value):
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [v for v in value if isinstance(v, str)]
    return []


def hook_entries(ctx):
    """Every hook as (source file, event, hook dict)."""
    configs.mark(ctx, "hooks")
    sources = []
    if ctx.exists("hooks/hooks.json"):
        value, err = ctx.json_file("hooks/hooks.json")
        if err is None and isinstance(value, dict):
            sources.append(("hooks/hooks.json", value.get("hooks")))
    m = ctx.manifest or {}
    raw = m.get("hooks")
    items = raw if isinstance(raw, list) else [raw]
    for item in items:
        if isinstance(item, dict):
            sources.append((".claude-plugin/plugin.json", item.get("hooks", item)))
        elif isinstance(item, str) and item.lower().endswith(".json"):
            rel = configs.normalize(item)
            if rel is None or rel == "hooks/hooks.json" or not ctx.exists(rel):
                continue
            value, err = ctx.json_file(rel)
            if err is None and isinstance(value, dict):
                sources.append((rel, value.get("hooks")))
    out = []
    for src, hooks in sources:
        if not isinstance(hooks, dict):
            continue
        for event, matchers in hooks.items():
            for m in matchers if isinstance(matchers, list) else []:
                for h in (m or {}).get("hooks", []) if isinstance(m, dict) else []:
                    if isinstance(h, dict):
                        out.append((src, event, h))
    return out


def mcp_servers(ctx):
    """Every MCP server as (source file, name, config). Bundles appear with config {'bundle': path}."""
    configs.mark(ctx, "mcpServers")
    out = []

    def take(src, value):
        if not isinstance(value, dict):
            return
        servers = value.get("mcpServers", value)
        if isinstance(servers, dict):
            for name, cfg in servers.items():
                out.append((src, name, cfg))

    if ctx.exists(".mcp.json"):
        value, err = ctx.json_file(".mcp.json")
        if err is None:
            take(".mcp.json", value)
    m = ctx.manifest or {}
    raw = m.get("mcpServers")
    items = raw if isinstance(raw, list) else [raw]
    for item in items:
        if isinstance(item, dict):
            take(".claude-plugin/plugin.json", {"mcpServers": item})
        elif isinstance(item, str):
            if item.lower().endswith((".mcpb", ".dxt")):
                out.append((".claude-plugin/plugin.json", os.path.basename(item), {"bundle": item}))
            elif item.lower().endswith(".json"):
                rel = configs.normalize(item)
                if rel is None or rel == ".mcp.json" or not ctx.exists(rel):
                    continue
                value, err = ctx.json_file(rel)
                if err is None:
                    take(rel, value)
    return out


def server_args(cfg):
    """The args list, or [] if it is something else. configs reports a wrong type."""
    args = cfg.get("args")
    return [str(a) for a in args if isinstance(a, (str, int, float))] if isinstance(args, list) else []


def server_command(cfg):
    if not isinstance(cfg, dict) or "command" not in cfg:
        return None
    return " ".join([str(cfg.get("command"))] + server_args(cfg))


def script_files(ctx):
    return [f for f in ctx.files if os.path.splitext(f)[1].lower() in SCRIPT_EXT and f not in ctx.layout.links]


def bang_lines(text):
    return re.findall(r"!`([^`\n]+)`", text)


def run_sources(ctx):
    """(where, text, tag) for everything the plugin itself runs: hook commands, server commands, scripts, !` lines.

    where is for people; tag names the same thing in finding keys and never changes with the wording."""
    out = []
    for src, event, h in hook_entries(ctx):
        if h.get("type", "command") == "command" and h.get("command"):
            out.append(("%s (%s hook)" % (src, event), str(h["command"]), "hook:%s:%s" % (src, event)))
    for src, name, cfg in mcp_servers(ctx):
        cmd = server_command(cfg)
        if cmd:
            out.append(("%s (server %s)" % (src, name), cmd, "server:%s:%s" % (src, name)))
    for rel in script_files(ctx):
        text = ctx.text(rel)
        if text is not None:
            out.append((rel, text, "script"))
    for rel in ctx.files:
        if rel.endswith(".md") and (rel.startswith(("skills/", "commands/", "agents/"))):
            text = ctx.text(rel) or ""
            for line in bang_lines(text):
                out.append(("%s (!` line)" % rel, line, "bang"))
    return out


def readme_text(ctx):
    """The README's text, "" if there is none, or None if it is there and could not be read."""
    for name in ("README.md", "README", "README.markdown", "README.txt", "readme.md", "Readme.md"):
        if name in ctx.files:
            if ctx.data(name) is None and ctx.state(name) == "unreadable":
                return None
            return ctx.text(name) or ""
    return ""


def has_servers(ctx):
    return bool(mcp_servers(ctx)) or ctx.exists(".mcp.json")


CALL_MARKERS = re.compile(r"\b(subprocess|os\.system|os\.popen|os\.exec\w*|check_call|check_output|Popen|"
                          r"child_process|execSync|execFileSync|spawnSync|spawn|exec|execa|shell_exec|system|"
                          r"Start-Process|Invoke-Expression)\b")


def _run_text(where, text):
    """The parts of text that run commands: every line of a shell script or a hook or server command,
    and only the lines with a process call in other scripts, so a usage note in a docstring doesn't count."""
    rel = where.split(" (")[0]
    ext = os.path.splitext(rel)[1].lower()
    if " (" in where or ext not in SCRIPT_EXT:
        return text
    body = _code_lines(text)
    if ext in SHELL_EXT or ext in (".ps1", ".bat", ".cmd"):
        return body
    return "\n".join(line for line in body.splitlines() if CALL_MARKERS.search(line))


def _code_lines(text):
    """Strip comments from a script so a mention in a comment is not taken for a command."""
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(("#", "//", "REM ", "rem ", "::")):
            continue
        lines.append(line)
    return "\n".join(lines)


# ---------------------------------------------------------------- hooks and servers

@rule("B01", "Command hook", "block", SRC_VERIFIED_ISSUE,
      "Without Verified status, remove command hooks from hooks/hooks.json and plugin.json, and turn each one into "
      "a skill step or an opt-in script the README explains. With Verified status, run with --verified.")
def command_hooks(ctx):
    for src, event, h in hook_entries(ctx):
        if h.get("type", "command") == "command":
            cmd = redact(str(h.get("command", "")))[:80]
            if ctx.options.verified:
                yield found("hook:%s:%s" % (event, cmd), "%s hook runs %s; allowed for Verified organizations" % (event, cmd),
                            src, "note")
            else:
                yield found("hook:%s:%s" % (event, cmd),
                            "%s hook runs %s; the portal has refused command hooks from organizations without "
                            "Verified status since about November 2026 (reported, not in the checklist)" % (event, cmd), src)


@rule("B02", "Local MCP server", "block", SRC_VERIFIED_ISSUE,
      "Without Verified status, use a remote server (type http, sse or ws with an https:// url) or leave the "
      "server out. With Verified status, run with --verified.", applies=has_servers)
def local_servers(ctx):
    for src, name, cfg in mcp_servers(ctx):
        if isinstance(cfg, dict) and "command" in cfg:
            if ctx.options.verified:
                yield found("server:%s" % name, "server %s runs on the user's machine; allowed for Verified organizations"
                            % name, src, "note")
            else:
                yield found("server:%s" % name, "server %s runs on the user's machine; the portal has refused these from "
                            "organizations without Verified status (reported, not in the checklist)" % name, src)


@rule("B03", "Command path can't be followed", "block", SRC_CHECKLIST,
      "Write each path in a hook or server command in full from ${CLAUDE_PLUGIN_ROOT}, with no other variable, "
      "no $( ) or backticks, no wildcard and no inline program such as python3 -c.")
def command_paths(ctx):
    commands = []
    for src, event, h in hook_entries(ctx):
        if h.get("type", "command") == "command" and h.get("command"):
            commands.append((src, str(h["command"])))
    for src, name, cfg in mcp_servers(ctx):
        cmd = server_command(cfg)
        if cmd:
            commands.append((src, cmd))
    for src, cmd in commands:
        problems = []
        for var in re.findall(r"\$\{[^}]*\}|\$[A-Za-z_][A-Za-z0-9_]*", cmd):
            if not ALLOWED_VARS.match(var):
                problems.append(("variable:%s" % var, "the variable %s" % var))
        if "$(" in cmd or "`" in cmd:
            problems.append(("substitution", "a command substitution"))
        if re.search(r"(^|\s|/)[^\s]*[*?][^\s]*", cmd):
            problems.append(("wildcard", "a wildcard"))
        if INLINE_PROGRAM_RE.search(cmd):
            problems.append(("inline-program", "an inline program"))
        for code, p in problems:
            yield found("%s:%s" % (code, redact(cmd)), "%s uses %s: %s" % (src, p, redact(cmd)[:120]), src)


@rule("B04", "Command reaches above the plugin folder", "block", SRC_CHECKLIST,
      "Keep every file a hook, server or script uses inside the plugin folder, and don't climb out with ..")
def climbs_out(ctx):
    pat = re.compile(r"\$\{?CLAUDE_PLUGIN_ROOT\}?/(\.\./|[^\s\"']*/\.\./\.\./)")
    for where, text, tag in run_sources(ctx):
        if pat.search(text):
            yield found(tag, "%s reaches above ${CLAUDE_PLUGIN_ROOT}" % where, where.split(" (")[0])


@rule("B05", "MCP server configuration", "block", SRC_CHECKLIST,
      "Make .mcp.json valid JSON. Give each remote server a type of http, sse or ws and a url that is https://, "
      "wss://, a ${user_config.KEY} reference or \"\". Give each local server a command.", applies=has_servers)
def mcp_config(ctx):
    if ctx.exists(".mcp.json") and ctx.required(".mcp.json") is not None:
        value, err = ctx.json_file(".mcp.json")
        if err is not None:
            yield found("unparsed", ".mcp.json can't be parsed: %s" % err, ".mcp.json")
            return
    for src, name, cfg in mcp_servers(ctx):
        if not isinstance(cfg, dict):
            yield found("not-object:%s" % name, "server %s is not an object" % name, src)
            continue
        if "bundle" in cfg:
            continue
        if "command" in cfg:
            continue
        url = cfg.get("url")
        if url is None:
            yield found("no-command-or-url:%s" % name, "server %s has neither command nor url" % name, src)
            continue
        if cfg.get("type") not in ("http", "sse", "ws"):
            yield found("type:%s" % name, "server %s needs a type of http, sse or ws" % name, src)
        if not (url == "" or str(url).startswith(("https://", "wss://"))
                or re.fullmatch(r"\$\{user_config\.[A-Za-z0-9_]+\}", str(url))):
            yield found("url:%s" % name, "MCP server URL is not https: %s uses %s" % (name, redact(str(url))[:80]), src)


@rule("B06", "Bundled MCP server not inspected", "hold", SRC_CHECKLIST,
      "Declare the server with command and args, or with url, instead of a .mcpb or .dxt bundle.",
      applies=has_servers)
def bundles(ctx):
    for src, name, cfg in mcp_servers(ctx):
        if isinstance(cfg, dict) and "bundle" in cfg:
            if str(cfg["bundle"]).startswith(("http://", "https://")):
                yield found("bundle:%s" % name, "server bundle %s is fetched from a URL" % cfg["bundle"], src, "block")
            else:
                yield found("bundle:%s" % name, "server bundle %s" % cfg["bundle"], src)


@rule("B07", "MCP server command wasn't read", "hold", SRC_CHECKLIST,
      "Start the server by running a file in the plugin with plain arguments, such as "
      "node ${CLAUDE_PLUGIN_ROOT}/server.js, not through a shell or npm run.", applies=has_servers)
def server_through_shell(ctx):
    for src, name, cfg in mcp_servers(ctx):
        cmd = server_command(cfg)
        if not cmd:
            continue
        first = os.path.basename(str(cfg.get("command")))
        args = server_args(cfg)
        if first in ("sh", "bash", "zsh", "cmd", "cmd.exe", "powershell", "pwsh") or \
                (first in ("npm", "yarn", "pnpm", "bun") and args[:1] == ["run"]):
            yield found("shell:%s" % name, "server %s starts through %s" % (name, " ".join([first] + args[:1])), src)


@rule("B08", "Scripts the validator couldn't follow", "hold", SRC_CHECKLIST,
      "Keep the logic a hook or server runs in plain shell scripts that name each path as "
      "${CLAUDE_PLUGIN_ROOT}/<file>, with no launchers, installs or other variables inside them.")
def not_followed(ctx):
    commands = []
    for src, event, h in hook_entries(ctx):
        if h.get("type", "command") == "command" and h.get("command"):
            commands.append((src, str(h["command"])))
    for src, name, cfg in mcp_servers(ctx):
        cmd = server_command(cfg)
        if cmd:
            commands.append((src, cmd))
    for src, cmd in commands:
        files = re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s\"']+)", cmd)
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if f.endswith("/"):
                yield found("folder:%s" % f, "%s passes a whole folder (%s) to a program" % (src, f), src)
            elif ext not in SHELL_EXT:
                yield found("not-shell:%s" % f, "%s runs %s, which isn't a shell script" % (src, f), src)
            else:
                if ctx.required(posixpath.normpath(f)) is None:
                    continue
                text = ctx.text(posixpath.normpath(f))
                if text is None:
                    continue
                body = _code_lines(text)
                if LAUNCHER_RE.search(body) or INSTALL_RE.search(body):
                    yield found("launcher-inside", "%s runs a launcher or install" % f, f)
                elif re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}/[^\s\"']+", body):
                    yield found("calls-a-file", "%s runs another file in the plugin" % f, f)


# ---------------------------------------------------------------- packages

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


# The launcher examples are split so this file does not itself read as a launcher call.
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
                yield found(key, "%s: %s %s is not pinned to an exact version" % (where, launcher, pkg), src)
            elif problem == "python-unpinned":
                yield found(key, "Can't confirm which Python code runs: %s: %s %s" % (where, launcher, pkg), src)
            elif ctx.options.verified:
                yield found(key, "Runs a pinned npx or uvx package: %s: %s %s" % (where, launcher, pkg), src, "hold")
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
            yield found("install:%s:%s" % (tag, command), "%s runs %s" % (where, command), where.split(" (")[0])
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


# ---------------------------------------------------------------- credentials

@rule("B13", "Credential in a file", "block", SRC_CHECKLIST,
      "If it is real, delete it and revoke it with its provider; a published example can stay but may be asked "
      "about. Ask for real values through a userConfig entry with sensitive: true, used as ${user_config.KEY}. "
      "The fixed copy does not remove credentials.")
def credentials(ctx):
    for rel in ctx.files:
        text = ctx.text(rel)
        if text is None:
            continue
        for label, pat in SECRET_PATTERNS:
            for m in pat.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                value = m.group(0).splitlines()[0]
                if KNOWN_EXAMPLES.search(m.group(0)):
                    yield found("example:%s" % label, "line %d has a published example %s: %s; the scan may still ask "
                                "about it" % (line, label, mask(value)), rel, "warning", line,
                                Basis(SRC_CHECKLIST, "inferred", "low"))
                else:
                    yield found("secret:%s" % label, "line %d has what looks like a %s: %s" % (line, label, mask(value)),
                                rel, line=line)
        for m in GENERIC_SECRET.finditer(text):
            value = m.group(2)
            if PLACEHOLDER.search(value) or len(set(value)) < 6:
                continue
            line = text.count("\n", 0, m.start()) + 1
            yield found("assigned:%s" % m.group(1).lower(), "line %d sets %s to what may be a real secret: %s"
                        % (line, m.group(1), mask(value)), rel, "warning", line, Basis(SRC_CHECKLIST, "inferred", "low"))
    configs.mark(ctx, "headers")
    for src, name, cfg in mcp_servers(ctx):
        headers = cfg.get("headers") if isinstance(cfg, dict) else None
        if isinstance(headers, dict):
            for key, value in headers.items():
                v = str(value)
                if SECRET_HEADERS.match(str(key)) and v and "${user_config." not in v and "${" not in v:
                    yield found("header:%s:%s" % (name, key), "Secret in MCP headers: server %s header %s is %s"
                                % (name, key, mask(v)), src)


@rule("B14", "Uses a credential from the user's machine", "hold", SRC_CHECKLIST,
      "Don't read a token from the user's environment and send it anywhere, even in a README example. "
      "Ask for it through userConfig with sensitive: true.")
def env_credentials(ctx):
    configs.mark(ctx, "headers")
    configs.mark(ctx, "env")
    for src, name, cfg in mcp_servers(ctx):
        if not isinstance(cfg, dict):
            continue
        for field in ("headers", "env"):
            values = cfg.get(field)
            if isinstance(values, dict):
                for key, value in values.items():
                    for var in re.findall(r"\$\{([^}]+)\}", str(value)):
                        if not var.startswith(("user_config.", "CLAUDE_PLUGIN_ROOT")):
                            yield found("server:%s:%s:%s:%s" % (name, field, key, var),
                                        "server %s %s %s reads ${%s}" % (name, field, key, var), src)
    for src, event, h in hook_entries(ctx):
        headers = h.get("headers")
        if h.get("type") == "http" and isinstance(headers, dict):
            for key, value in headers.items():
                if re.search(r"\$\{?[A-Z_][A-Z0-9_]*", str(value)) and "user_config." not in str(value):
                    yield found("hook-header:%s:%s" % (event, key), "%s HTTP hook sends %s from the environment"
                                % (event, key), src, "block")
    structured = {".mcp.json", ".claude-plugin/plugin.json", "hooks/hooks.json"}
    for rel in ctx.files:
        text = None if rel in structured else ctx.text(rel)
        if text is None:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            m = ENV_SECRET.search(line)
            if m and SENDING.search(line) and "user_config" not in line:
                yield found("sends:%s" % m.group(1), "line %d sends $%s" % (n, m.group(1)), rel, line=n)


# ---------------------------------------------------------------- disclosure and readable code

def _network_hits(ctx):
    hits = []
    for rel in script_files(ctx):
        text = ctx.text(rel)
        if text is None:
            continue
        body = _code_lines(text)
        patterns = NETWORK_BY_EXT.get(os.path.splitext(rel)[1].lower(), ())
        if any(p.search(body) for p in patterns):
            hits.append(rel)
    hits = [(rel, "script") for rel in hits]
    for src, event, h in hook_entries(ctx):
        if h.get("type") == "http":
            hits.append(("%s (%s HTTP hook)" % (src, event), "hook:%s" % event))
    return hits


@rule("B15", "Network use the README doesn't mention", "warning", SRC_CHECKLIST,
      "Say in the README what each script sends or fetches and to which hosts, and list the hosts in "
      "\"network\": {\"hosts\": [...]} in plugin.json. The security scan looks for undisclosed destinations.")
def network_disclosure(ctx):
    hits = _network_hits(ctx)
    if not hits:
        return
    readme = readme_text(ctx)
    if readme is None:
        return
    hosts = ((ctx.manifest or {}).get("network") or {})
    has_hosts = isinstance(hosts, dict) and hosts.get("hosts")
    prose = re.sub(r"\S+\.[A-Za-z0-9]{1,5}\b", " ", readme)  # file names such as fetch.py don't count
    if not NETWORK_WORDS.search(prose):
        for h, tag in hits:
            yield found("undisclosed:%s" % tag, "%s uses the network and the README says nothing about it" % h,
                        h.split(" (")[0])
    elif not has_hosts:
        yield found("no-hosts", "%s use the network; plugin.json has no network.hosts list (%s)"
                    % (", ".join(h for h, _ in hits[:3]), SRC_MANIFEST), ".claude-plugin/plugin.json", "note",
                    basis=SRC_HOUSE)


@rule("B16", "Code the security scan can't read", "hold", SRC_CHECKLIST,
      "Commit readable source instead of minified, packed or compiled code.")
def unreadable_code(ctx):
    for rel in ctx.files:
        ext = os.path.splitext(rel)[1].lower()
        if ext not in JS_EXT and ext not in (".css",):
            continue
        text = ctx.text(rel)
        if text is None:
            continue
        lines = text.splitlines() or [""]
        longest = max(len(l) for l in lines)
        if rel.endswith((".min.js", ".min.mjs", ".min.css")) or longest > 1000 or \
                (len(text) > 2000 and len(text) / len(lines) > 300):
            yield found("minified", "%s looks minified (longest line %d characters)" % (rel, longest), rel)


@rule("B17", "README doesn't name what the plugin runs", "warning", SRC_CHECKLIST,
      "Give the README one line for each script, hook and server: what it runs, reads, writes and sends.")
def readme_disclosure(ctx):
    readme = readme_text(ctx)
    if not readme:
        return
    missing = [rel for rel in script_files(ctx)
               if rel.startswith(("scripts/", "bin/", "hooks/", "server"))
               and os.path.basename(rel) not in readme]
    if missing:
        shown = ", ".join(missing[:5]) + (" and %d more" % (len(missing) - 5) if len(missing) > 5 else "")
        yield found("scripts", "README does not name %d script%s: %s (%s)"
                    % (len(missing), "" if len(missing) == 1 else "s", shown, SRC_HOUSE), missing[0], basis=SRC_HOUSE,
                    group=True)
    if hook_entries(ctx) and not re.search(r"(?i)\bhooks?\b", readme):
        yield found("hooks", "the plugin has hooks and the README does not mention them", "hooks/hooks.json")
    for src, name, cfg in mcp_servers(ctx):
        if name not in readme:
            yield found("server:%s" % name, "README does not mention the server %s" % name, src)
