"""Files the directory accepts only from Verified organizations. Standard library only.

The published checklist doesn't state this rule. It comes from the report the developer
portal's Validate button showed on 2026-12-31, put here in our own words. SubmitReady
checks the parts that can be decided from a file's name and content; the README lists
the parts it doesn't check.
"""
import os
import re

from ..core import images
from ..core.engine import SRC_VALIDATE, found, rule
from ..core.evidence import Basis

KIB = 1024
MAX_NON_IMAGE = 500 * KIB
MAX_SVG = 256 * KIB
MAX_GIF_HEIGHT = 10240
NAMED = 10

PLAIN_EXT = {".md", ".markdown", ".txt", ".json", ".yaml", ".yml"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
PLAIN_NAMES = {"license", "licence", "copying", "readme", ".gitignore"}
PACKAGE_CONFIG = {".npmrc", ".yarnrc", ".yarnrc.yml", "pip.conf", "uv.toml", "bunfig.toml", ".pypirc"}
CODE_EXT = {".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".rb", ".pl",
            ".ps1", ".bat", ".cmd", ".php", ".go", ".rs", ".lua", ".java", ".c", ".cpp", ".h", ".cs",
            ".swift", ".kt", ".html", ".htm", ".css"}
PACKAGE_FILES = {"package.json", "package-lock.json", "npm-shrinkwrap.json", "yarn.lock", "pnpm-lock.yaml",
                 "pnpm-workspace.yaml", "bun.lock", "bun.lockb", "requirements.txt", "pyproject.toml",
                 "pipfile", "pipfile.lock", "uv.lock", "poetry.lock", "cargo.toml", "cargo.lock", "go.mod",
                 "go.sum", "gemfile", "gemfile.lock", "composer.json", "composer.lock"}
BUILD_FILES = {"makefile", "cmakelists.txt", "taskfile.yml", "taskfile.yaml", "compose.yaml", "compose.yml",
               "docker-compose.yml", "docker-compose.yaml", "dockerfile", "meson.build"}
INSTRUCTION_FILES = {"claude.md", "claude.local.md", "agents.md"}
CLAUDE_FOLDERS = {"skills", "commands", "agents", "rules"}
SVG_ACTIVE = re.compile(rb"<\s*(script|style|animate\w*|set|a|image|foreignObject)\b|<!DOCTYPE|data:", re.I)


def _problem(ctx, rel):
    """(code, reason, result) if this file is restricted, else None. A result of None means the rule's own.

    The code goes into the finding's key, so it stays when the reason is reworded."""
    parts = rel.split("/")
    name = parts[-1].lower()
    ext = os.path.splitext(name)[1]
    folders = parts[:-1]
    if name in INSTRUCTION_FILES:
        return "instructions", "instruction files (put instructions in skills/)", None
    if name in PACKAGE_FILES or name in PACKAGE_CONFIG or (ext == ".txt" and "requirements" in [f.lower() for f in folders]):
        return "package-files", "package manager files", None
    if name in BUILD_FILES or rel.endswith(".vscode/tasks.json"):
        return "build-files", "build files", None
    if name == ".claude-directory-proof.json":
        return "left-out", "files an install leaves out", None
    if "node_modules" in folders or any(
            a == ".claude" and b in CLAUDE_FOLDERS for a, b in zip(folders, folders[1:])):
        return "claude-folders", "files in node_modules or .claude folders", None
    if ".claude" in folders and ext == ".json":
        return "settings", "settings files in a .claude folder", None
    if ".claude-plugin" in folders:
        own = folders == [".claude-plugin"] and (name in ("plugin.json", "marketplace.json") or ext in IMAGE_EXT)
        if not own:
            return "plugin-folder", "extra files in a .claude-plugin folder", None
    data = ctx.data(rel)
    if data is None:
        return None
    if data.startswith(b"#!"):
        return "shebang", "scripts (start with #!)", None
    if ext in CODE_EXT:
        return "programs", "scripts and programs", None
    if ext in IMAGE_EXT:
        ok = data.startswith(b"\0\0\x01\0") if ext == ".ico" else images.kind(data) is not None
        if not ok:
            return "not-images", "files named as images that aren't images", None
        dims = images.size(data) if ext == ".gif" else None
        if dims and dims[1] >= MAX_GIF_HEIGHT:
            return "tall-gif", "GIF images 10,240 pixels or taller", None
        return None
    if ext == ".svg":
        if len(data) > MAX_SVG or SVG_ACTIVE.search(data):
            return "svg", "SVG files that are too large or do more than draw", None
        return None
    if not ctx.is_text(rel) or b"\0" in data:
        return "binary", "binary or non UTF-8 files", None
    if ext in PLAIN_EXT or name in PLAIN_NAMES:
        return None
    return "other", "other file types, which may be restricted (check by hand)", "warning"


@rule("L28", "File accepted only from Verified organizations", "block", SRC_VALIDATE,
      "Remove these files or move them out of the plugin folder, or ask for Verified status in the "
      "developer portal and run with --verified.", applies=lambda ctx: not ctx.options.verified)
def restricted_files(ctx):
    if ctx.options.verified:
        return
    groups = {}
    total = 0
    for rel in ctx.files:
        if rel in ctx.layout.links:
            continue
        if os.path.splitext(rel)[1].lower() not in IMAGE_EXT:
            total += ctx.size(rel)
        problem = _problem(ctx, rel)
        if problem:
            groups.setdefault(problem, []).append(rel)
    for (code, reason, result), paths in sorted(groups.items(), key=lambda g: g[0][1]):
        shown = ", ".join(paths[:NAMED])
        if len(paths) > NAMED:
            shown += " and %d more" % (len(paths) - NAMED)
        yield found(code, "%d %s: %s" % (len(paths), reason, shown), paths[0], result,
                    basis=Basis(SRC_VALIDATE, "inferred", "low") if code == "other" else None, group=True)
    if total > MAX_NON_IMAGE:
        yield found("total-size", "files other than images add up to %d KiB (limit 500 KiB)" % (total // KIB))
