"""Safe file writing for submitready. Standard library only.

Every write:
- never replaces one of the run's input files, and never lands inside a
  folder that the run only reads (the plugin being checked);
- never writes through a symbolic link, a hard link, or a linked folder;
- lands atomically: the bytes go to a temporary file in the same folder,
  are flushed to disk, and then replace the target in one rename.
"""
import os
import tempfile


class RefusedWrite(Exception):
    pass


def is_below(path, base):
    """True if path is base or inside it, compared after resolving links."""
    path = os.path.normcase(os.path.realpath(path))
    base = os.path.normcase(os.path.realpath(base))
    if path == base or path.startswith(base.rstrip(os.sep) + os.sep):
        return True
    # Two spellings can name one folder, as capitals do on macOS, so compare what is on disk too.
    while os.path.exists(base):
        try:
            if os.path.exists(path) and os.path.samefile(path, base):
                return True
        except OSError:
            pass
        parent = os.path.dirname(path)
        if parent == path:
            break
        path = parent
    return False


def check_folder(folder):
    """Raise RefusedWrite if folder is inside the current folder by its path, but a link leads out of it.

    Links above the current folder (such as /tmp or /var on macOS) are fine.
    """
    base = os.path.realpath(os.getcwd())
    folder = os.path.abspath(folder)
    if is_below(folder, base):
        return
    here = os.path.dirname(folder)
    while True:
        if is_below(here, base):
            raise RefusedWrite("%s goes through a linked folder that leads out of %s" % (folder, base))
        parent = os.path.dirname(here)
        if parent == here:
            return
        here = parent


def check_target(path, inputs=(), read_only=(), replace_ok=False):
    """Raise RefusedWrite if writing to path is not safe.

    inputs: files this run reads; the target may not be any of them.
    read_only: folders this run only reads; the target may not be inside one.
    """
    path = os.path.normpath(os.path.abspath(path))
    if os.path.islink(path):
        raise RefusedWrite("%s is a link; write to a regular file instead" % path)
    check_folder(os.path.dirname(path))
    for folder in read_only:
        if is_below(path, folder) or is_below(os.path.dirname(path), folder):
            raise RefusedWrite("%s is inside %s, which this run only reads" % (path, folder))
    if os.path.exists(path):
        if os.path.isdir(path):
            raise RefusedWrite("%s is a folder" % path)
        for src in inputs:
            try:
                if os.path.exists(src) and os.path.samefile(path, src):
                    raise RefusedWrite("%s is one of this run's inputs; choose another output" % path)
            except OSError:
                pass
        if os.stat(path).st_nlink > 1:
            raise RefusedWrite("%s has other hard links; writing would change them too" % path)
        if not replace_ok:
            raise RefusedWrite("%s already exists; pass --replace to replace it" % path)
    parent = os.path.dirname(path)
    if not os.path.isdir(parent):
        raise RefusedWrite("folder %s does not exist" % parent)


def write_bytes(path, data, inputs=(), read_only=(), replace_ok=False, mode=None):
    path = os.path.normpath(os.path.abspath(path))
    check_target(path, inputs, read_only, replace_ok)
    parent = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=parent)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        if mode is not None:
            os.chmod(tmp, mode)
        # Check again right before the rename, so a link made meanwhile is not followed.
        check_target(path, inputs, read_only, replace_ok)
        os.replace(tmp, path)
    except BaseException:
        if os.path.lexists(tmp):
            os.unlink(tmp)
        raise


def write_text(path, text, inputs=(), read_only=(), replace_ok=False):
    write_bytes(path, text.encode("utf-8"), inputs, read_only, replace_ok)


def make_new_folder(path, read_only=()):
    """Create path as a new, empty folder. Refuse if it exists or sits inside a read-only folder."""
    path = os.path.normpath(os.path.abspath(path))
    if os.path.lexists(path):
        raise RefusedWrite("%s already exists; choose a new folder" % path)
    for folder in read_only:
        if is_below(path, folder) or is_below(os.path.dirname(path), folder):
            raise RefusedWrite("%s is inside %s, which this run only reads" % (path, folder))
    check_folder(os.path.dirname(path))
    if not os.path.isdir(os.path.dirname(path)):
        raise RefusedWrite("folder %s does not exist" % os.path.dirname(path))
    os.mkdir(path)
    return path


def make_subfolders(base, rel_dir):
    """Create rel_dir under base one level at a time, refusing links on the way."""
    here = base
    for part in [p for p in rel_dir.split("/") if p]:
        if part in (".", ".."):
            raise RefusedWrite("folder name %r is not allowed" % part)
        here = os.path.join(here, part)
        if os.path.islink(here):
            raise RefusedWrite("%s is a link" % here)
        if not os.path.isdir(here):
            os.mkdir(here)
    return here
