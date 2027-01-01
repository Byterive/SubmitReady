"""Read a plugin folder without changing it. Standard library only.

Finds the plugin folder (the one that holds .claude-plugin/plugin.json),
lists the files the directory would read, and reads them without following
symbolic links or junctions out of the folder. Environment files are listed
by name and never opened.
"""
import os
import re
import stat
import subprocess

from . import safe_write

MANIFEST = os.path.join(".claude-plugin", "plugin.json")
SKIP_DIRS = {".git"}
# Git settings that could make git run a program or fetch something while it lists files.
SAFE_GIT = ["-c", "core.fsmonitor=", "-c", "core.untrackedCache=false", "-c", "protocol.allow=never",
            "-c", "core.hooksPath=" + os.devnull]

ENV_NAMES = {".env", ".envrc", ".dev.vars", ".flaskenv"}
ENV_TEMPLATE_SUFFIXES = (".example", ".sample", ".template", ".dist")
ENV_TEMPLATE_NAMES = {"example.env", "sample.env", "template.env", "env.example", "env.sample",
                      "env.template", "env.dist"}


def _is_env(name):
    return name in ENV_NAMES or name.startswith((".env.", ".dev.vars.")) or name.endswith(".env")


def _env_part(part):
    part = part.lower().rstrip(" .")  # Windows ignores trailing dots and spaces
    if part in ENV_TEMPLATE_NAMES:
        return "template"
    for suffix in ENV_TEMPLATE_SUFFIXES:
        if part.endswith(suffix) and _is_env(part[:-len(suffix)]):
            return "template"
    return "secret" if _is_env(part) else None


def env_kind(rel):
    """"secret" or "template" for an environment file or anything in an environment folder, else None.

    Decided from the name alone. Neither kind is ever opened.
    """
    parts = rel.replace("\\", "/").split("/")
    if any(_env_part(p) == "secret" for p in parts[:-1]):
        return "secret"
    return _env_part(parts[-1])


def env_root(rel):
    """The shortest part of rel that makes it an environment file, so a folder is reported once."""
    parts = rel.replace("\\", "/").split("/")
    for i, part in enumerate(parts):
        if _env_part(part) == "secret":
            return "/".join(parts[:i + 1])
    return rel


def is_junction(path):
    try:
        tag = getattr(os.lstat(path), "st_reparse_tag", 0)
    except OSError:
        return False
    return bool(tag) and tag == getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", None)


def is_link(path):
    """True for a symbolic link or a Windows junction."""
    return os.path.islink(path) or is_junction(path)


class Layout:
    """What is in a plugin folder.

    root        absolute path of the plugin folder
    files       relative POSIX paths of every file entry, links included
    links       the entries in files that are symbolic links or junctions
    submodules  paths of Git submodules (gitlinks)
    repo_root   the Git work tree that holds the plugin, or None
    from_git    True when the list came from git (ignored files left out)
    unreadable  (path, reason) for each folder or entry that could not be listed
    git_unused  True for a Git checkout that git could not list, so Git-only facts are unknown
    ignored     True when Git ignores every file here, so they were listed from the disk
    """

    def __init__(self, root, files, links, submodules, repo_root, from_git, unreadable=(), git_unused=False,
                 ignored=False):
        self.root = root
        self.files = files
        self.links = links
        self.submodules = submodules
        self.repo_root = repo_root
        self.from_git = from_git
        self.unreadable = list(unreadable)
        self.git_unused = git_unused
        self.ignored = ignored


def find_plugins(path, depth=3, failed=None):
    """Return every folder at or below path (up to depth levels) that holds .claude-plugin/plugin.json.

    Folders that could not be listed are added to failed.
    """
    path = os.path.abspath(path)
    found = []

    def onerror(error):
        if failed is not None:
            failed.append(os.path.relpath(error.filename or path, path))

    for dirpath, dirnames, _ in os.walk(path, followlinks=False, onerror=onerror):
        rel = os.path.relpath(dirpath, path)
        level = 0 if rel == "." else rel.count(os.sep) + 1
        dirnames[:] = sorted(d for d in dirnames
                             if d not in SKIP_DIRS and d != "node_modules"
                             and not is_link(os.path.join(dirpath, d)))
        if os.path.isfile(os.path.join(dirpath, MANIFEST)) and not is_link(os.path.join(dirpath, ".claude-plugin")):
            found.append(dirpath)
            dirnames[:] = []
        if level >= depth:
            dirnames[:] = []
    return found


def find_git(avoid):
    """The git program on PATH as a full path, or None.

    Only absolute PATH entries outside avoid count. Starting "git" by name would let
    Windows, or a relative PATH entry, run a program from the folder being checked.
    """
    name = "git.exe" if os.name == "nt" else "git"
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        entry = entry.strip('"')
        if not os.path.isabs(entry) or safe_write.is_below(entry, avoid):
            continue
        full = os.path.join(entry, name)
        if os.path.isfile(full) and os.access(full, os.X_OK):
            return full
    return None


def _git_env():
    """The caller's environment without the variables that point git at another repository."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_") or k.upper() == "GIT_EXEC_PATH"}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0", LC_ALL="C")
    return env


def run_git(args, cwd):
    """(output, error text) of a git command that only reads."""
    git = find_git(cwd)
    if git is None:
        raise OSError("git was not found")
    done = subprocess.run([git] + SAFE_GIT + args, cwd=cwd, env=_git_env(), stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, check=True, timeout=60)
    # A file name need not be UTF-8. Replacing its bytes would make the file look deleted.
    return done.stdout.decode("utf-8", "surrogateescape"), done.stderr.decode("utf-8", "replace")


def git_top(root):
    try:
        out = run_git(["rev-parse", "--show-toplevel"], root)[0].strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return out or None


def _first_link(root, name, seen):
    """The first folder on the way to name that is a link or junction, or None."""
    parts = name.split("/")
    for i in range(1, len(parts)):
        prefix = "/".join(parts[:i])
        if prefix not in seen:
            seen[prefix] = is_link(os.path.join(root, prefix))
        if seen[prefix]:
            return prefix
    return None


def _from_git(root):
    staged = run_git(["ls-files", "-z", "--stage", "--", "."], root)[0]
    names, submodules = set(), set()
    for entry in staged.split("\0"):
        if not entry:
            continue
        meta, _, name = entry.partition("\t")
        mode = meta.split(" ")[0]
        if mode == "160000":
            submodules.add(name)
            continue
        names.add(name)
    others, warnings = run_git(["ls-files", "-z", "--others", "--exclude-standard", "--", "."], root)
    names.update(n for n in others.split("\0") if n)
    unreadable = {}
    for folder in re.findall(r"could not open directory '(.+?)/?'", warnings):
        unreadable[folder] = "the folder could not be listed"
    present, seen = set(), {}
    for name in names:
        name = _first_link(root, name.rstrip("/"), seen) or name.rstrip("/")
        # Deleted but still staged files are not on disk; the commit would still hold them,
        # but this check reads the working folder.
        try:
            os.lstat(os.path.join(root, name))
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError:
            unreadable[os.path.dirname(name) or name] = "the folder could not be listed"
            continue
        present.add(name)
    present = sorted(present)
    links = {n for n in present if is_link(os.path.join(root, n))}
    return present, links, sorted(submodules), sorted(unreadable.items())


def _from_walk(root):
    files, links, unreadable = [], set(), []

    def failed(error):
        rel = os.path.relpath(error.filename or root, root).replace(os.sep, "/")
        if rel == ".":
            raise error
        unreadable.append((rel, "the folder could not be listed"))

    for dirpath, dirnames, filenames in os.walk(root, followlinks=False, onerror=failed):
        keep = []
        for d in sorted(dirnames):
            if d in SKIP_DIRS:
                continue
            full = os.path.join(dirpath, d)
            if is_link(full):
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
            if is_link(full):
                links.add(rel)
    return sorted(files), links, [], unreadable


def _in_checkout(root):
    """True if root or a folder above it holds .git."""
    while True:
        if os.path.exists(os.path.join(root, ".git")):
            return True
        parent = os.path.dirname(root)
        if parent == root:
            return False
        root = parent


def read_layout(root, walk=False):
    """The files of the plugin at root.

    Git says which files a repository would hold. walk lists every file on disk instead,
    for a fixed copy: it is checked as written, whatever ignores apply where it was put.
    """
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        raise OSError("not a folder: %s" % root)
    top = git_top(root)
    if top is not None:
        try:
            files, links, subs, unreadable = _from_git(root)
        except (OSError, subprocess.SubprocessError):
            pass
        else:
            ignored = False
            if walk or not (files or subs):
                on_disk = _from_walk(root)
                # Files are there and Git lists none of them: it ignores them all.
                ignored = not walk and bool(on_disk[0])
                if walk or ignored:
                    files, links, _, unreadable = on_disk
            return Layout(root, files, links, subs, top, True, unreadable, ignored=ignored)
    files, links, subs, unreadable = _from_walk(root)
    return Layout(root, files, links, subs, None, False, unreadable, _in_checkout(root))


def safe_path(root, rel):
    """Return the full path of rel if reading it stays inside root without following a link, else None."""
    full = os.path.join(root, *rel.split("/"))
    here = root
    for part in rel.split("/"):
        here = os.path.join(here, part)
        if is_link(here):
            return None
    real_root = os.path.realpath(root)
    real = os.path.realpath(full)
    if real != real_root and not real.startswith(real_root.rstrip(os.sep) + os.sep):
        return None
    if not os.path.isfile(full):
        return None
    return full


def read_bytes(root, rel, limit=None):
    """Read a file inside root.

    Returns None for a link, a folder, a path that leaves root or an environment file.
    """
    if env_kind(rel) or (os.name == "nt" and ":" in rel):
        return None
    full = safe_path(root, rel)
    if full is None:
        return None
    # The name on disk can differ from the one asked for, such as a Windows short name.
    if env_kind(os.path.relpath(os.path.realpath(full), os.path.realpath(root))):
        return None
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(full, flags)
    with os.fdopen(fd, "rb") as fh:
        return fh.read() if limit is None else fh.read(limit)


def file_size(root, rel):
    full = os.path.join(root, *rel.split("/"))
    return os.lstat(full).st_size
