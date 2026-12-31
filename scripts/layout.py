"""Read a plugin folder without changing it. Standard library only.

Finds the plugin folder (the one that holds .claude-plugin/plugin.json),
lists the files the directory would read, and reads them without following
symbolic links out of the folder.
"""
import os
import subprocess

MANIFEST = os.path.join(".claude-plugin", "plugin.json")
SKIP_DIRS = {".git"}
# Git settings that could make git run a program while it lists files.
SAFE_GIT = ["-c", "core.fsmonitor=", "-c", "core.untrackedCache=false", "-c", "protocol.allow=never"]


class Layout:
    """What is in a plugin folder.

    root        absolute path of the plugin folder
    files       relative POSIX paths of every file entry, symbolic links included
    links       the entries in files that are symbolic links
    submodules  paths of Git submodules (gitlinks)
    repo_root   the Git work tree that holds the plugin, or None
    from_git    True when the list came from git (ignored files left out)
    """

    def __init__(self, root, files, links, submodules, repo_root, from_git):
        self.root = root
        self.files = files
        self.links = links
        self.submodules = submodules
        self.repo_root = repo_root
        self.from_git = from_git


def find_plugins(path, depth=3):
    """Return every folder at or below path (up to depth levels) that holds .claude-plugin/plugin.json."""
    path = os.path.abspath(path)
    found = []
    for dirpath, dirnames, _ in os.walk(path, followlinks=False):
        rel = os.path.relpath(dirpath, path)
        level = 0 if rel == "." else rel.count(os.sep) + 1
        dirnames[:] = sorted(d for d in dirnames
                             if d not in SKIP_DIRS and d != "node_modules"
                             and not os.path.islink(os.path.join(dirpath, d)))
        if os.path.isfile(os.path.join(dirpath, MANIFEST)) and not os.path.islink(os.path.join(dirpath, ".claude-plugin")):
            found.append(dirpath)
            dirnames[:] = []
        if level >= depth:
            dirnames[:] = []
    return found


def _git(args, cwd):
    return subprocess.run(["git"] + SAFE_GIT + args, cwd=cwd, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, check=True, timeout=60).stdout


def git_top(root):
    try:
        out = _git(["rev-parse", "--show-toplevel"], root).decode("utf-8", "replace").strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return out or None


def _from_git(root):
    staged = _git(["ls-files", "-z", "--stage", "--", "."], root).decode("utf-8", "replace")
    files, submodules = set(), set()
    for entry in staged.split("\0"):
        if not entry:
            continue
        meta, _, name = entry.partition("\t")
        mode = meta.split(" ")[0]
        if mode == "160000":
            submodules.add(name)
            continue
        files.add(name)
    others = _git(["ls-files", "-z", "--others", "--exclude-standard", "--", "."], root).decode("utf-8", "replace")
    files.update(n for n in others.split("\0") if n)
    # Deleted but still staged files are not on disk; the commit would still hold them,
    # but this check reads the working folder.
    present = sorted(n for n in files if os.path.lexists(os.path.join(root, n)))
    links = {n for n in present if os.path.islink(os.path.join(root, n))}
    return present, links, sorted(submodules)


def _from_walk(root):
    files, links = [], set()
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        keep = []
        for d in sorted(dirnames):
            if d in SKIP_DIRS:
                continue
            full = os.path.join(dirpath, d)
            if os.path.islink(full):
                rel = os.path.relpath(full, root).replace(os.sep, "/")
                files.append(rel)
                links.add(rel)
            else:
                keep.append(d)
        dirnames[:] = keep
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            files.append(rel)
            if os.path.islink(full):
                links.add(rel)
    return sorted(files), links, []


def read_layout(root):
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        raise OSError("not a folder: %s" % root)
    top = git_top(root)
    if top is not None:
        try:
            files, links, subs = _from_git(root)
            return Layout(root, files, links, subs, top, True)
        except (OSError, subprocess.SubprocessError):
            pass
    files, links, subs = _from_walk(root)
    return Layout(root, files, links, subs, None, False)


def safe_path(root, rel):
    """Return the full path of rel if reading it stays inside root without following a link, else None."""
    full = os.path.join(root, *rel.split("/"))
    here = root
    for part in rel.split("/"):
        here = os.path.join(here, part)
        if os.path.islink(here):
            return None
    real_root = os.path.realpath(root)
    real = os.path.realpath(full)
    if real != real_root and not real.startswith(real_root.rstrip(os.sep) + os.sep):
        return None
    if not os.path.isfile(full):
        return None
    return full


def read_bytes(root, rel, limit=None):
    """Read a file inside root, or return None for a link, a folder or a path that leaves root."""
    full = safe_path(root, rel)
    if full is None:
        return None
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(full, flags)
    with os.fdopen(fd, "rb") as fh:
        return fh.read() if limit is None else fh.read(limit)


def file_size(root, rel):
    full = os.path.join(root, *rel.split("/"))
    return os.lstat(full).st_size
