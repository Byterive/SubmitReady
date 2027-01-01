"""Layout, manifest, README, licence and file rules for submitready.

Each rule says what the plugin directory checks before it lists a plugin, in
our own words, with the page it comes from. Read on 2026-12-31.
"""
import os
import re
import stat
import subprocess
import unicodedata

from ..core import images
from ..core import layout
from ..core.engine import (SRC_BUILD, SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VALIDATE, code_parts, found, rule,
                           strip_code)
from ..core.evidence import Basis

KIB = 1024
MIB = 1024 * KIB
MAX_TEXT_FILE = 256 * KIB
MAX_ANY_FILE = 5 * MIB
MAX_FILES = 512
MIN_README_WORDS = 40
MAX_REPO_PACKED = 50 * MIB      # GitHub archive size; we can only estimate it from file sizes
MAX_REPO_UNPACKED = 256 * MIB
MAX_REPO_ENTRIES = 10000

SYSTEM_FILES = {".ds_store", "thumbs.db", "desktop.ini"}
SYSTEM_DIRS = {"__macosx"}
WINDOWS_DEVICES = ({"con", "prn", "aux", "nul"} | {"com%d" % i for i in range(1, 10)}
                   | {"lpt%d" % i for i in range(1, 10)})
NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")
PATH_FOLDER_RE = re.compile(r"^[A-Za-z0-9._-]+$")
RESERVED_WHOLE = {"claude", "anthropic", "anthropics", "claude-code", "claude-mods",
                  "official", "plugin", "mcp", "test"}
RESERVED_PREFIXES = ("claude-", "anthropic-", "anthropics-", "cc-plugin-")
GENERIC_WORDS = {"test", "tests", "plugin", "plugins", "tool", "tools", "demo", "example",
                 "sample", "my", "helper", "helpers", "util", "utils", "skill", "skills",
                 "kit", "starter", "mcp", "server", "app", "new", "hello", "world",
                 "basic", "simple", "official", "default", "dev", "temp"}
LFS_POINTER = b"version https://git-lfs.github.com/spec/v1"
README_NAMES = ("README.md", "README", "README.markdown", "README.txt", "readme.md", "Readme.md")
LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "LICENCE.md", "COPYING")

# Top-level keys of plugin.json, from the plugins reference.
KNOWN_KEYS = {
    "$schema", "name", "displayName", "version", "description", "author", "homepage",
    "repository", "license", "keywords", "metadata", "icon", "documentationUrl", "supportUrl",
    "privacyPolicyUrl", "termsOfServiceUrl", "defaultEnabled", "engines", "dependencies",
    "network", "userConfig", "types", "channels", "skills", "commands", "agents", "hooks",
    "mcpServers", "lspServers", "outputStyles", "workflows", "experimental",
}
COMPONENT_KEYS = ("skills", "commands", "agents", "hooks", "mcpServers", "lspServers",
                  "outputStyles", "workflows")
EXPERIMENTAL_KEYS = {"themes", "monitors", "evals"}
LISTING_URLS = ("homepage", "documentationUrl", "supportUrl", "privacyPolicyUrl", "termsOfServiceUrl")
COMPONENT_DIRS = {"skills", "commands", "agents", "hooks", "output-styles", "workflows",
                  "monitors", "themes"}
INVISIBLE = set("\u00ad\u061c\u180e\u200b\u200c\u200d\u200e\u200f\u202a\u202b\u202c\u202d\u202e"
                "\u2060\u2061\u2062\u2063\u2064\u2066\u2067\u2068\u2069\ufeff")


def _norm_key(key):
    return re.sub(r"[^a-z0-9]", "", key.lower())


def _ext(rel):
    return os.path.splitext(rel)[1].lower()


def _top_name(ctx, names):
    for name in names:
        if name in ctx.files:
            return name
    return None


# ---------------------------------------------------------------- folder layout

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


def _needs_git(ctx):
    if ctx.layout.git_unused:
        ctx.incomplete("this is a Git checkout and git could not be used")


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


@rule("L09", "Link, submodule or Git LFS pointer", "block", SRC_CHECKLIST,
      "Commit the real file or folder in its place. The fixed copy skips links and reports them.")
def links_and_pointers(ctx):
    _needs_git(ctx)  # submodules are only found through git
    for rel in sorted(ctx.layout.links):
        junction = layout.is_junction(os.path.join(ctx.root, rel))
        yield found("link", "this is a %s" % ("Windows junction, a kind of link" if junction else "symbolic link"), rel)
    for rel in ctx.layout.submodules:
        yield found("submodule", "this is a Git submodule", rel)
    if ctx.exists(".gitmodules"):
        yield found("gitmodules", "the plugin has a .gitmodules file", ".gitmodules")
    for rel in ctx.files:
        if rel in ctx.layout.links:
            continue
        data = ctx.data(rel)
        if data is not None and len(data) < 1024 and data.startswith(LFS_POINTER):
            yield found("lfs-pointer", "this is a Git LFS pointer, not the file", rel)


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


# ---------------------------------------------------------------- README and licence

@rule("L15", "README missing or too short", "block", SRC_CHECKLIST,
      "Add README.md to the plugin folder with at least 40 words outside code blocks.")
def readme(ctx):
    name = _top_name(ctx, README_NAMES)
    if name is None:
        yield found("missing", "README missing")
        return
    if ctx.data(name) is None and ctx.state(name) == "unreadable":
        return
    text = ctx.text(name) or ""
    words = len(re.findall(r"[^\W_][\w'\-]*", strip_code(text)))
    if words < MIN_README_WORDS:
        yield found("too-short", "README has %d words outside code; it needs %d" % (words, MIN_README_WORDS), name)


@rule("L16", "License missing", "block", SRC_CHECKLIST,
      "Add a LICENSE file to the plugin folder, or set license in plugin.json to an SPDX id such as MIT.")
def licence(ctx):
    m = ctx.manifest or {}
    if not m.get("license") and _top_name(ctx, LICENSE_NAMES) is None:
        yield found("missing", "no LICENSE file and no license in plugin.json")


# ---------------------------------------------------------------- manifest

@rule("L17", "Listing icon", "warning", SRC_MANIFEST,
      "Put a square PNG (we suggest 512 or 1024 pixels) at .claude-plugin/icon.png and set \"icon\": "
      "\"./.claude-plugin/icon.png\" in plugin.json (icon.jpg for a JPEG). The fixed copy sets the field when it finds a square image.")
def icon(ctx):
    m = ctx.manifest
    if m is None:
        return
    value = m.get("icon")
    if not value:
        # The directory picks up this file without an icon field.
        for rel in (".claude-plugin/icon.png", ".claude-plugin/icon.jpg"):
            if rel in ctx.files:
                if ctx.data(rel) is None and ctx.state(rel) == "unreadable":
                    return
                dims = images.size(ctx.data(rel) or b"")
                if not dims:
                    yield found("not-an-image", "icon %s is not an image we can read" % rel, rel)
                elif dims[0] != dims[1]:
                    yield found("not-square", "icon is %d by %d pixels; make it square (%s)"
                                % (dims[0], dims[1], SRC_HOUSE), rel, basis=SRC_HOUSE)
                return
        yield found("no-icon", "plugin.json has no icon, so the listing has none; earlier Byterive submissions were "
                    "sent back for this", ".claude-plugin/plugin.json", basis=SRC_HOUSE)
        return
    if not isinstance(value, str):
        yield found("not-a-string", "icon must be a path string", ".claude-plugin/plugin.json", "block",
                    basis=Basis(SRC_MANIFEST, "inferred"))
        return
    if ".." in value.split("/"):
        yield found("climbs-out", "Path climbs out of the plugin: icon %s" % value, ".claude-plugin/plugin.json",
                    "block", basis=Basis(SRC_MANIFEST, "inferred"))
        return
    if not value.startswith("./"):
        yield found("no-dot-slash", "icon path %s must start with ./" % value, ".claude-plugin/plugin.json", "block",
                    basis=Basis(SRC_MANIFEST, "inferred"))
        return
    rel = value[2:]
    if rel not in ctx.files:
        yield found("not-in-folder", "icon %s is not in the plugin folder" % value, ".claude-plugin/plugin.json",
                    "block", basis=Basis(SRC_MANIFEST, "inferred"))
        return
    if _ext(rel) == ".svg":
        yield found("svg", "icon is an SVG; a square PNG shows the same everywhere", rel, "note", basis=SRC_HOUSE)
        return
    if rel not in (".claude-plugin/icon.png", ".claude-plugin/icon.jpg"):
        yield found("other-location", "icon is at %s; the portal asks for .claude-plugin/icon.png (icon.jpg for a "
                    "JPEG)" % rel, rel, "note", basis=SRC_VALIDATE)
    data = ctx.data(rel)
    if data is None and ctx.state(rel) == "unreadable":
        return
    dims = images.size(data or b"")
    if not dims:
        yield found("not-an-image", "icon %s is not a PNG, JPEG, GIF or WebP image we can read" % value, rel)
    elif dims[0] != dims[1]:
        yield found("not-square", "icon is %d by %d pixels; make it square (%s)" % (dims[0], dims[1], SRC_HOUSE), rel,
                    basis=SRC_HOUSE)


@rule("L18", "Plugin name", "block", SRC_CHECKLIST,
      "Build the name from your own product name in lowercase letters, digits and hyphens, up to 64 "
      "characters. Don't use claude, anthropic, official, plugin, mcp or test as the whole name or as a prefix.")
def name_rules(ctx):
    m = ctx.manifest
    if m is None:
        return
    where = ".claude-plugin/plugin.json"
    name = m.get("name")
    if not isinstance(name, str) or not name:
        yield found("no-name", "plugin.json has no name", where)
        return
    if any(ord(c) > 127 for c in name):
        yield found("non-ascii", "Non-ASCII identifier: %r" % name, where)
        return
    if not NAME_RE.match(name):
        yield found("pattern", "%r breaks the pattern of lowercase letters, digits and hyphens" % name, where, "warning")
    low = re.sub(r"[-_.\s]+", "-", name.lower()).strip("-")
    words = low.split("-")
    if low in RESERVED_WHOLE or low.startswith(RESERVED_PREFIXES):
        yield found("reserved", "Name is taken: %s is reserved for Anthropic" % name, where)
    elif "official" in words and ({"claude", "anthropic", "anthropics"} & set(words)):
        yield found("official", "Name is taken: %s puts official beside claude or anthropic" % name, where)
    elif {"claude", "anthropic", "anthropics"} & set(words):
        yield found("reads-as-anthropic", "%s reads as one of Anthropic's own plugins" % name, where, "warning",
                    basis=SRC_MANIFEST)
    elif all(w in GENERIC_WORDS for w in words):
        yield found("generic", "Name may be confused with an existing listing: %s is only generic words" % name, where,
                    "hold")


def _scripts(text):
    found = set()
    for ch in text:
        if not ch.isalpha():
            continue
        try:
            found.add(unicodedata.name(ch).split(" ")[0])
        except ValueError:
            found.add("UNKNOWN")
    return found


@rule("L19", "Look-alike or invisible characters", "block", SRC_CHECKLIST,
      "Write displayName and author.name in one writing system, and delete invisible characters.")
def lookalikes(ctx):
    m = ctx.manifest
    if m is None:
        return
    author = m.get("author")
    values = [("displayName", m.get("displayName"))]
    if isinstance(author, dict):
        values.append(("author.name", author.get("name")))
    for field, value in values:
        if not isinstance(value, str):
            continue
        hidden = [c for c in value if c in INVISIBLE or unicodedata.category(c) == "Cf"]
        if hidden:
            yield found("invisible:%s" % field, "%s has invisible characters (%s)"
                        % (field, ", ".join("U+%04X" % ord(c) for c in hidden)), ".claude-plugin/plugin.json")
        scripts = _scripts(value)
        if len(scripts) > 1:
            yield found("mixed-scripts:%s" % field, "%s mixes writing systems: %s" % (field, ", ".join(sorted(scripts))),
                        ".claude-plugin/plugin.json")


@rule("L20", "Component key spelling", "block", SRC_CHECKLIST,
      "Spell component keys exactly as the plugins reference does (hooks, mcpServers, lspServers, outputStyles), "
      "at the top level of plugin.json and not inside experimental.")
def key_spelling(ctx):
    m = ctx.manifest
    if m is None:
        return
    where = ".claude-plugin/plugin.json"
    norm_components = {_norm_key(k): k for k in COMPONENT_KEYS}
    for key in m:
        if key in KNOWN_KEYS:
            continue
        right = norm_components.get(_norm_key(key))
        if right:
            yield found("misspelled:%s" % key, "%r should be spelled %r" % (key, right), where)
        elif _norm_key(key) in {_norm_key(k) for k in KNOWN_KEYS}:
            yield found("spelling:%s" % key, "%r is not spelled as the plugins reference spells it" % key, where,
                        "warning", basis=Basis(SRC_CHECKLIST, "inferred", "low"))
    exp = m.get("experimental")
    if isinstance(exp, dict):
        for key in exp:
            if key in COMPONENT_KEYS or _norm_key(key) in norm_components:
                yield found("in-experimental:%s" % key, "%s is inside experimental; move it to the top level" % key, where)


def _paths(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for v in value:
            if isinstance(v, str):
                yield v


@rule("L21", "Path climbs out of the plugin", "block", SRC_CHECKLIST,
      "Point every component path in plugin.json inside the plugin folder, starting with ./ and without ..")
def component_paths(ctx):
    m = ctx.manifest
    if m is None:
        return
    where = ".claude-plugin/plugin.json"
    for key in COMPONENT_KEYS:
        for p in _paths(m.get(key)):
            if ".." in re.split(r"[\\/]", p):
                yield found("climbs-out:%s:%s" % (key, p), "%s path %s climbs out of the plugin" % (key, p), where)
            elif os.path.isabs(p) or re.match(r"^[A-Za-z]:", p):
                yield found("absolute:%s:%s" % (key, p), "%s path %s is absolute" % (key, p), where)
            elif not (p.startswith("./") or p == "."):
                yield found("no-dot-slash:%s:%s" % (key, p), "%s path %s must start with ./" % (key, p), where,
                            basis=Basis(SRC_MANIFEST, None, "medium" if key == "mcpServers" and p.startswith("https://")
                                        else None))


@rule("L22", "description, author or version not set", "warning", SRC_CHECKLIST,
      "Set description, author (with name) and version in plugin.json, and raise version with every release.")
def basics(ctx):
    m = ctx.manifest
    if m is None:
        return
    for field in ("description", "version", "author"):
        if not m.get(field):
            yield found("no-%s" % field, "plugin.json has no %s" % field, ".claude-plugin/plugin.json")


@rule("L23", "Listing link is not https", "warning", SRC_MANIFEST,
      "Set homepage, documentationUrl, supportUrl, privacyPolicyUrl and termsOfServiceUrl to https:// addresses.")
def listing_urls(ctx):
    m = ctx.manifest
    if m is None:
        return
    for field in LISTING_URLS:
        value = m.get(field)
        if value and not str(value).startswith("https://"):
            yield found("not-https:%s" % field, "%s is %s" % (field, value), ".claude-plugin/plugin.json",
                        basis=SRC_HOUSE if field == "homepage" else None)


@rule("L24", "Image or font file that the plugin's code could run", "refused", SRC_VALIDATE,
      "Take the file's name out of commands, scripts and settings, keep it out of bin/, or remove it. In the "
      "README, show images with Markdown image syntax only.")
def image_in_code(ctx):
    media = [f for f in ctx.files if _ext(f) in images.IMAGE_EXT | images.FONT_EXT]
    if not media:
        return
    for rel in ctx.files:
        if rel == ".claude-plugin/plugin.json" or rel in media:
            continue
        text = ctx.text(rel)
        if text is None:
            continue
        code = code_parts(text) if _ext(rel) in (".md", ".markdown", ".txt", "") else text
        for img in media:
            if img in code:
                # The published checklist holds these; the portal refuses them without Verified status.
                yield found("names:%s" % img, "%s names the bundled file %s in code" % (rel, img), rel,
                            "hold" if ctx.options.verified else None,
                            basis=SRC_CHECKLIST if ctx.options.verified else None)


def _bad(code, message, line=None):
    error = ValueError(message)
    error.code, error.line = code, line
    return error


def front_matter(text):
    """Simple YAML front matter: a dict of top-level keys to raw values, None if absent.

    Raises ValueError when the block is opened but not closed or a line can't be read.
    """
    if not text.startswith("---"):
        return None
    lines = text.splitlines()
    try:
        end = [l.rstrip() for l in lines[1:]].index("---") + 1
    except ValueError:
        raise _bad("unclosed", "front matter is not closed with ---")
    data, key = {}, None
    for number, line in enumerate(lines[1:end], 2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line[:len(line) - len(line.lstrip())]:
            raise _bad("tab-indent", "front matter is indented with a tab")
        if line[0] in " -":
            if key is None:
                raise _bad("indented-start", "front matter starts with an indented line")
            data[key] = (data[key] + "\n" + line).strip()
            continue
        if ":" not in line:
            # The line itself is not shown: it could hold a secret.
            raise _bad("no-colon", "front matter line %d has no colon" % number, number)
        key, _, value = line.partition(":")
        key = key.strip()
        data[key] = value.strip()
    return data


@rule("L25", "Front matter", "block", SRC_CHECKLIST,
      "Start each skill, command and agent file with valid YAML front matter between --- lines, with "
      "description as one text value.")
def front_matters(ctx):
    for rel in ctx.files:
        parts = rel.split("/")
        is_skill = parts[-1] == "SKILL.md"
        is_cmd = len(parts) >= 2 and parts[0] in ("commands", "agents") and rel.endswith(".md")
        if not (is_skill or is_cmd):
            continue
        text = ctx.text(rel)
        if text is None:
            continue
        try:
            fm = front_matter(text)
        except ValueError as exc:
            yield found(getattr(exc, "code", "unreadable"), "%s" % exc, rel, line=getattr(exc, "line", None))
            continue
        if fm is None:
            yield found("none", "no front matter", rel, "warning")
            continue
        desc = fm.get("description", "")
        if not desc:
            yield found("no-description", "no description", rel, "warning")
        elif desc.startswith(("-", "[", "{")) or desc.startswith("\n-"):
            yield found("description-not-text", "description must be text, not a list or object", rel)
        if is_skill and len(parts) >= 2:
            name = fm.get("name", "").strip("\"'")
            if name and name != parts[-2]:
                yield found("name-mismatch", "name %s does not match its folder %s" % (name, parts[-2]), rel,
                            "warning", basis=SRC_HOUSE)


@rule("L26", "Component folder or file spelling", "block", SRC_CHECKLIST,
      "Use the exact names Claude Code expects: skills/<name>/SKILL.md, commands/, agents/, hooks/hooks.json.")
def component_spelling(ctx):
    seen = set()
    for rel in ctx.files:
        parts = rel.split("/")
        top = parts[0]
        if len(parts) > 1 and top.lower() in COMPONENT_DIRS and top != top.lower() and top not in seen:
            seen.add(top)
            yield found("folder-case", "folder %s/ should be %s/" % (top, top.lower()), top + "/")
        if len(parts) > 1 and top == "skill" and parts[-1].lower() == "skill.md":
            yield found("skill-folder", "skills go in skills/, not skill/", rel)
        if top == "skills" and parts[-1].lower() == "skill.md" and parts[-1] != "SKILL.md":
            yield found("skill-file-case", "%s should be named SKILL.md" % parts[-1], rel)
        if top == "hooks" and len(parts) == 2 and parts[1].lower() == "hooks.json" and parts[1] != "hooks.json":
            yield found("hooks-file-case", "%s should be hooks.json" % parts[1], rel)


@rule("L27", "hooks/hooks.json named in plugin.json", "warning", SRC_CHECKLIST,
      "Remove ./hooks/hooks.json from the hooks field; Claude Code loads it on its own. The fixed copy removes it.")
def hooks_named(ctx):
    m = ctx.manifest
    if m is None:
        return
    for p in _paths(m.get("hooks")):
        if p.lstrip("./") == "hooks/hooks.json":
            yield found("hooks-json-listed", "hooks lists %s" % p, ".claude-plugin/plugin.json")
