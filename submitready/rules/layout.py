"""Folder layout, repository and file rules (L01-L14).

Each rule says what the plugin directory checks before it lists a plugin, in
our own words, with the page it comes from.
"""
import os
import posixpath
import re
import stat
import subprocess

from ..core import images
from ..core import layout
from ..core.engine import SRC_BUILD, SRC_CHECKLIST, found, rule
from ..core.evidence import Basis
# The shared names are also importable from here, where they used to be defined.
from .common import (COMPONENT_DIRS, COMPONENT_KEYS, EXPERIMENTAL_KEYS, KIB, KNOWN_KEYS, LFS_POINTER, LICENSE_NAMES,
                     LISTING_URLS, MAX_ANY_FILE, MAX_TEXT_FILE, MIB, README_NAMES, SYSTEM_DIRS, SYSTEM_FILES, _ext,
                     _needs_git, _paths)
from .readers import run_sources

MAX_FILES = 512
MAX_REPO_PACKED = 50 * MIB      # GitHub archive size; we can only estimate it from file sizes
MAX_REPO_UNPACKED = 256 * MIB
MAX_REPO_ENTRIES = 10000


WINDOWS_DEVICES = ({"con", "prn", "aux", "nul"} | {"com%d" % i for i in range(1, 10)}
                   | {"lpt%d" % i for i in range(1, 10)})


PATH_FOLDER_RE = re.compile(r"^[A-Za-z0-9._-]+$")


@rule("L01", "No plugin.json", "block", SRC_CHECKLIST,
      "Put the manifest at .claude-plugin/plugin.json inside the plugin folder, and check that folder.")
def no_manifest(ctx):
    if ctx.manifest_error == "missing":
        yield found("missing", "there is no .claude-plugin/plugin.json in this folder", ".claude-plugin/plugin.json")


@rule("L02", "plugin.json can't be read", "block", SRC_CHECKLIST,
      "Make plugin.json valid JSON with one top-level object; run claude plugin validate for the exact error.")
def bad_manifest(ctx):
    err = ctx.manifest_error
    if ctx.manifest_state == "invalid":
        yield found("unread", "plugin.json can't be read: %s" % err, ".claude-plugin/plugin.json")


@rule("L03", "Top-level bin/ folder", "block", SRC_BUILD,
      "Move the files to scripts/ and call them as ${CLAUDE_PLUGIN_ROOT}/scripts/<name>. "
      "The fixed copy does the move and updates bin/ paths that start from ${CLAUDE_PLUGIN_ROOT}.")
def top_level_bin(ctx):
    if any(f == "bin" or f.startswith("bin/") for f in ctx.files):
        yield found("bin-folder", "claude.ai and Cowork don't install a plugin with a top-level bin/ folder", "bin/")


@rule("L04", "macOS or Windows system file", "block", SRC_CHECKLIST,
      "Delete the file and add it to .gitignore. The fixed copy leaves these files out.")
def system_files(ctx):
    for rel in ctx.files:
        parts = [p.lower() for p in rel.split("/")]
        if parts[-1] in SYSTEM_FILES or any(p in SYSTEM_DIRS for p in parts):
            yield found("system-file", "this is a macOS or Windows system file", rel)


@rule("L05", "Couldn't validate that repository: file name", "stops", SRC_CHECKLIST,
      "Rename it: no colon, no trailing dot or space, and no Windows device name such as con or prn.")
def file_names(ctx):
    for rel in ctx.files:
        for part in rel.split("/"):
            stem = part.split(".")[0].lower()
            if ":" in part or part.endswith(".") or part.endswith(" ") or stem in WINDOWS_DEVICES:
                yield found("invalid-name", "%r is not a valid name on Windows or macOS" % part, rel)
                break


@rule("L06", "Couldn't validate that repository: names differ only by capitals", "stops",
      SRC_CHECKLIST, "Rename one of the two so the names differ by more than capital letters.")
def case_clash(ctx):
    seen = {}
    for rel in ctx.files:
        parts = rel.split("/")
        for i in range(1, len(parts) + 1):
            path = "/".join(parts[:i])
            key = path.lower()
            if key in seen and seen[key] != path:
                yield found("case-clash", "%s and %s differ only by capital letters" % (seen[key], path), path)
            seen.setdefault(key, path)


@rule("L07", "Couldn't validate that repository: plugin path", "stops", SRC_CHECKLIST,
      "Name each folder from the repository root to the plugin with letters, digits, dots, hyphens "
      "and underscores only, and type the path in the portal with the same capitals.",
      applies=lambda ctx: ctx.layout.git_unused or
      (bool(ctx.layout.repo_root) and os.path.relpath(ctx.root, ctx.layout.repo_root) != "."))
def plugin_path(ctx):
    _needs_git(ctx)
    top = ctx.layout.repo_root
    if not top:
        return
    rel = os.path.relpath(ctx.root, top)
    if rel == ".":
        return
    for part in rel.split(os.sep):
        if not PATH_FOLDER_RE.match(part):
            yield found("folder:%s" % part, "folder %r on the path to the plugin has other characters" % part,
                        rel.replace(os.sep, "/"))


def _lines_above(path):
    """A file above the plugin: [] if there is none. OSError means it is there and could not be read."""
    try:
        info = os.lstat(path)
    except (FileNotFoundError, NotADirectoryError):
        return []
    if not stat.S_ISREG(info.st_mode):
        return []  # Git does not follow a linked .gitattributes either
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.readlines()


def _gitattributes_lines(ctx):
    """(where, line number, code) for .gitattributes in the plugin, at the repository root and in folders above."""
    for rel in ctx.files:
        if rel.split("/")[-1] == ".gitattributes":
            text = ctx.text(rel) or ""
            for n, line in enumerate(text.splitlines(), 1):
                yield rel, n, line.split("#", 1)[0], "inside"
    top = ctx.layout.repo_root
    if not top:
        return
    here = os.path.dirname(ctx.root)
    real_top = os.path.realpath(top)
    while os.path.realpath(here).startswith(real_top) and os.path.realpath(ctx.root) != real_top:
        path = os.path.join(here, ".gitattributes")
        label = os.path.relpath(path, ctx.root).replace(os.sep, "/")
        try:
            lines = _lines_above(path)
        except OSError:
            ctx.problem(label, "unreadable", "it could not be opened")
            ctx.incomplete("could not read %s" % label)
            lines = []
        for n, line in enumerate(lines, 1):
            yield label, n, line.split("#", 1)[0], "above"
        if os.path.realpath(here) == real_top:
            break
        here = os.path.dirname(here)


@rule("L08", "Couldn't validate that repository: .gitattributes", "stops", SRC_CHECKLIST,
      "Delete export-ignore, export-subst and filter (Git LFS included) lines from .gitattributes. "
      "The fixed copy removes them from the plugin's own .gitattributes files.")
def gitattributes(ctx):
    _needs_git(ctx)  # files above the plugin are only found through git
    for where, n, code, _ in _gitattributes_lines(ctx):
        for attr in ("export-ignore", "export-subst"):
            if re.search(r"(^|\s)[-!]?%s(\s|$|=)" % attr, code):
                yield found(attr, "line %d sets %s" % (n, attr), where, line=n)
        if re.search(r"(^|\s)filter=", code):
            yield found("filter", "line %d sets a filter, which rewrites file contents" % n, where, line=n)
        # The checklist says "other attributes that rewrite file contents" without naming them. These are the
        # ones Git's documentation describes as rewriting. Unset forms, text=auto and eol=lf are not reported.
        for token in code.split()[1:]:
            if token == "ident" or token.startswith("working-tree-encoding="):
                attr = token.split("=")[0]
                yield found(attr, "line %d sets %s, which rewrites file contents" % (n, attr), where, line=n,
                            basis=Basis(SRC_CHECKLIST, "inferred", "low"))
            elif token == "eol=crlf":
                yield found("eol-crlf", "line %d sets eol=crlf, which changes line endings on the way out" % n, where,
                            line=n, severity="warning", basis=Basis(SRC_CHECKLIST, "inferred", "low"))


LOADED_FOLDERS = tuple(COMPONENT_DIRS) + (".claude-plugin",)
LOADED_FILES = (".mcp.json", ".lsp.json", "SKILL.md") + README_NAMES + LICENSE_NAMES
ROOT_USE_RE = re.compile(r"\$\{?CLAUDE_PLUGIN_ROOT\}?/([^\s\"'`)\]]+)")


def _named_paths(ctx):
    """Paths plugin.json names as components, and paths that commands, skills and scripts read from the plugin."""
    m = ctx.manifest or {}
    exp = m.get("experimental") if isinstance(m.get("experimental"), dict) else {}
    values = [m.get(k) for k in COMPONENT_KEYS + ("icon", "themes", "monitors")]
    values += [exp.get("themes"), exp.get("monitors")]
    named = [p for v in values for p in _paths(v) if "://" not in p]
    texts = [text for _, text, _ in run_sources(ctx)]
    for rel in ctx.files:
        if rel.startswith(("skills/", "commands/", "agents/")) and rel.endswith(".md"):
            texts.append(ctx.text(rel) or "")
    named += [p for text in texts for p in ROOT_USE_RE.findall(text)]
    return {posixpath.normpath(p.replace("\\", "/")).rstrip(".,:;") for p in named} - {".", ""}


def _loaded(rel, named):
    """Would Claude Code load or run what is at rel?"""
    if rel in LOADED_FILES or any(rel == d or rel.startswith(d + "/") for d in LOADED_FOLDERS):
        return True
    return any(rel == p or rel.startswith(p + "/") or p.startswith(rel + "/") for p in named)


def _inside(ctx, rel):
    """Where a link points, read from the link itself without following it: is that a file of the plugin?

    Only a relative target counts. An absolute one names this machine's checkout and breaks everywhere else."""
    try:
        target = os.readlink(os.path.join(ctx.root, rel))
    except OSError:
        return False
    if os.path.isabs(target) or os.path.splitdrive(target)[0]:
        return False
    base = os.path.dirname(os.path.join(ctx.root, rel))
    full = os.path.normcase(os.path.normpath(os.path.join(base, target)))
    root = os.path.normcase(os.path.normpath(ctx.root))
    if not full.startswith(root + os.sep):
        return False
    inner = os.path.relpath(full, root).replace(os.sep, "/")
    inner = os.path.normcase(inner).replace(os.sep, "/")
    held = [os.path.normcase(f).replace(os.sep, "/") for f in ctx.files if f not in ctx.layout.links]
    return any(f == inner or f.startswith(inner + "/") for f in held)


def _gitmodule_paths(ctx):
    """The submodule folders .gitmodules names: all that shows of them outside a Git checkout."""
    text = ctx.text(".gitmodules") if ctx.exists(".gitmodules") else None
    found_paths = re.findall(r"(?m)^[ \t]*path[ \t]*=[ \t]*(.+?)[ \t]*$", text or "")
    return [posixpath.normpath(p.strip('"')) for p in found_paths]


@rule("L09", "Link, submodule or Git LFS pointer", "block", SRC_CHECKLIST,
      "Commit the real file or folder in its place. The fixed copy skips links and reports them.")
def links_and_pointers(ctx):
    _needs_git(ctx)  # submodules are only found through git
    entries = []
    for rel in sorted(ctx.layout.links):
        junction = layout.is_junction(os.path.join(ctx.root, rel))
        entries.append(("link", "this is a %s" % ("Windows junction, a kind of link" if junction
                                                  else "symbolic link"), rel))
    entries += [("submodule", "this is a Git submodule", rel) for rel in ctx.layout.submodules]
    entries += [("submodule", ".gitmodules names this as a Git submodule", rel) for rel in _gitmodule_paths(ctx)
                if rel not in ctx.layout.submodules]
    for rel in ctx.files:
        if rel in ctx.layout.links:
            continue
        data = ctx.data(rel)
        if data is not None and len(data) < 1024 and data.startswith(LFS_POINTER):
            entries.append(("lfs-pointer", "this is a Git LFS pointer, not the file", rel))
    named = _named_paths(ctx) if entries else set()
    for key, what, rel in entries:
        if _loaded(rel, named):
            yield found(key, "%s, and the plugin loads it" % what, rel)
        elif key == "link" and _inside(ctx, rel):
            yield found(key, "%s to a file of the plugin; nothing listed as loaded uses it" % what, rel,
                        severity="warning")
        else:
            ctx.incomplete("what is behind %s was not inspected" % rel)
            yield found(key, "%s; nothing listed as loaded uses it, and what is behind it was not inspected" % what,
                        rel, severity="warning")
    if ctx.exists(".gitmodules"):
        yield found("gitmodules", "the plugin has a .gitmodules file", ".gitmodules", severity="warning")


@rule("L10", "Repository too large to validate: file over 5 MiB", "stops", SRC_CHECKLIST,
      "Shrink the file below 5 MiB or remove it from the plugin folder.")
def huge_files(ctx):
    for rel in ctx.files:
        if rel in ctx.layout.links:
            continue
        size = ctx.size(rel)
        if size >= MAX_ANY_FILE:
            yield found("file-too-large", "%s is %d bytes" % (rel, size), rel)


@rule("L11", "Repository too large to validate", "stops", SRC_CHECKLIST,
      "Keep the repository under 256 MiB unpacked and under 10,000 files and folders, and under 50 MiB "
      "as GitHub archives it. Move large or unrelated files to another repository.")
def repo_size(ctx):
    _needs_git(ctx)  # without git only the plugin's files are counted, not the repository
    top = ctx.layout.repo_root or ctx.root
    try:
        names = [n for n in layout.run_git(["ls-files", "-z"], top)[0].split("\0") if n]
    except (OSError, subprocess.SubprocessError):
        if ctx.layout.repo_root:
            ctx.incomplete("git could not list the repository")
        names = [os.path.relpath(os.path.join(ctx.root, f), top) for f in ctx.files]
    folders = set()
    total = 0
    for n in names:
        parts = n.split("/")
        for i in range(1, len(parts)):
            folders.add("/".join(parts[:i]))
        try:
            total += os.lstat(os.path.join(top, n)).st_size
        except OSError:
            pass
    entries = len(names) + len(folders)
    if entries >= MAX_REPO_ENTRIES:
        yield found("entries", "the repository has %d files and folders" % entries)
    if total >= MAX_REPO_UNPACKED:
        yield found("unpacked-size", "the repository holds %d MiB of files" % (total // MIB))
    elif total >= MAX_REPO_PACKED:
        yield found("archive-size", "the repository holds %d MiB of files; GitHub's archive may pass 50 MiB"
                    % (total // MIB), severity="warning", basis=Basis(SRC_CHECKLIST, "inferred", "low"))


@rule("L12", "Files the validator couldn't inspect: large text file", "hold", SRC_CHECKLIST,
      "Keep every file that isn't an image or font under 256 KiB: split it, or move it out of the plugin.")
def large_text(ctx):
    for rel in ctx.files:
        if rel in ctx.layout.links or _ext(rel) in images.IMAGE_EXT | images.FONT_EXT:
            continue
        size = ctx.size(rel)
        if MAX_TEXT_FILE <= size < MAX_ANY_FILE:
            yield found("large-file", "%s is %d KiB" % (rel, size // KIB), rel)


@rule("L13", "Files the validator couldn't inspect: too many files", "hold", SRC_CHECKLIST,
      "Keep the plugin to 512 files or fewer; move test data and drafts out of the plugin folder.")
def file_count(ctx):
    if len(ctx.files) > MAX_FILES:
        yield found("file-count", "the plugin folder has %d files" % len(ctx.files))


@rule("L14", "Files the validator couldn't inspect: binary file", "hold", SRC_CHECKLIST,
      "Keep only text, whole PNG, JPEG, GIF or WebP images, SVG and fonts. Remove .ico, .pdf, .zip and "
      "compiled files, or replace them with text.")
def binaries(ctx):
    for rel in ctx.files:
        if rel in ctx.layout.links:
            continue
        ext = _ext(rel)
        if ext in images.FONT_EXT or ext == ".svg":
            continue
        data = ctx.data(rel)
        if data is None:
            continue
        if ext in images.IMAGE_EXT:
            if not images.is_complete(data):
                yield found("partial-image", "%s is not a whole %s image" % (rel, ext.lstrip(".").upper()), rel)
            continue
        if not ctx.is_text(rel):
            yield found("not-text", "%s is not text, an image or a font" % rel, rel,
                        basis=Basis(SRC_CHECKLIST, None, "medium") if ext == ".ico" else None)
