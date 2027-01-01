"""Write a fixed copy of a plugin to a new folder. The original is never changed.

Only fixes that can't change what the plugin does are made:
- macOS and Windows system files are left out;
- symbolic links and submodules are left out (and reported);
- environment files are left out without being opened;
- export-ignore, export-subst and filter lines are removed from .gitattributes;
- a top-level bin/ folder moves to scripts/, and ${CLAUDE_PLUGIN_ROOT}/bin/ paths are updated;
- the icon is copied to .claude-plugin/, an existing icon field is pointed at it, and plugin.json loses a
  hooks entry that names hooks/hooks.json.
Everything else in the report needs a person to decide.
"""
import json
import os
import re
import stat

from . import images
from . import layout
from . import safe_write
from ..rules.layout import SYSTEM_DIRS, SYSTEM_FILES

ICON_CANDIDATES = ("assets/icon.png", "icon.png", ".claude-plugin/icon.png", "assets/logo.png", "logo.png",
                   "images/icon.png", "assets/icon.jpg", "icon.jpg")
TEXT_EXT = {".md", ".json", ".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".txt", ".yml",
            ".yaml", ".toml", ".ps1", ".bat", ".cmd"}


def _is_system(rel):
    parts = [p.lower() for p in rel.split("/")]
    return parts[-1] in SYSTEM_FILES or any(p in SYSTEM_DIRS for p in parts)


def _clean_gitattributes(data):
    out, removed = [], 0
    # surrogateescape writes back the very bytes that were read, even ones that are not UTF-8.
    for line in data.decode("utf-8", "surrogateescape").splitlines(keepends=True):
        code = line.split("#", 1)[0]
        if re.search(r"(^|\s)[-!]?(export-ignore|export-subst)(\s|$|=)", code) or re.search(r"(^|\s)filter=", code):
            removed += 1
            continue
        out.append(line)
    return "".join(out).encode("utf-8", "surrogateescape"), removed


def _json_bytes(value):
    text = json.dumps(value, indent=2, ensure_ascii=False)
    try:
        return (text + "\n").encode("utf-8")
    except UnicodeEncodeError:  # half a surrogate pair: keep it as the \u escape it was written as
        return (json.dumps(value, indent=2) + "\n").encode("ascii")


def _read(root, rel):
    try:
        return layout.read_bytes(root, rel)
    except OSError:
        return None


def plan(root):
    """Return (entries, changes, manifest) where entries maps new relative path -> (source rel, bytes or None)."""
    lay = layout.read_layout(root)
    changes = []
    entries = {}
    files = lay.files
    has_bin = any(f.startswith("bin/") for f in files)
    left = set()
    for path, _ in lay.unreadable:
        changes.append("left out %s; it could not be listed" % path)
    for rel in files:
        if layout.env_kind(rel):
            top = layout.env_root(rel)
            if top not in left:
                left.add(top)
                changes.append("left out %s; environment files are never opened or copied" % top)
            continue
        if _is_system(rel):
            changes.append("left out the system file %s" % rel)
            continue
        if rel in lay.links:
            changes.append("left out the link %s; commit the real file instead" % rel)
            continue
        target = rel
        if has_bin and rel.startswith("bin/"):
            target = "scripts/" + rel[4:]
            if target in files:
                changes.append("kept %s where it is, because %s already exists" % (rel, target))
                target = rel
            else:
                changes.append("moved %s to %s" % (rel, target))
        entries[target] = (rel, None)
    for rel in lay.submodules:
        changes.append("left out the submodule %s" % rel)

    # .gitattributes
    for target, (src, _) in list(entries.items()):
        if target.split("/")[-1] == ".gitattributes":
            data = _read(root, src)
            if data is None:
                continue
            new, removed = _clean_gitattributes(data)
            if removed:
                entries[target] = (src, new)
                changes.append("removed %d export or filter line%s from %s" % (removed, "" if removed == 1 else "s", target))

    # bin/ paths in text files
    if has_bin:
        moved = [t for t, (s, _) in entries.items() if s.startswith("bin/") and t.startswith("scripts/")]
        if moved:
            for target, (src, data) in list(entries.items()):
                if os.path.splitext(target)[1].lower() not in TEXT_EXT and target != ".claude-plugin/plugin.json":
                    continue
                raw = data if data is not None else _read(root, src)
                if raw is None or b"\0" in raw[:8192]:
                    continue
                txt = raw.decode("utf-8", "surrogateescape")
                new = re.sub(r"(\$\{CLAUDE_PLUGIN_ROOT\}|\$CLAUDE_PLUGIN_ROOT)/bin/", r"\1/scripts/", txt)
                if new != txt:
                    entries[target] = (src, new.encode("utf-8", "surrogateescape"))
                    changes.append("changed bin/ paths to scripts/ in %s" % target)

    # plugin.json
    manifest = None
    mpath = ".claude-plugin/plugin.json"
    if mpath in entries:
        src, data = entries[mpath]
        raw = data if data is not None else _read(root, src)
        try:
            manifest = json.loads(raw.decode("utf-8")) if raw is not None else None
        except (UnicodeDecodeError, ValueError):
            manifest = None
        if isinstance(manifest, dict):
            changed = False
            value = manifest.get("icon")
            has_default = any(c in entries for c in (".claude-plugin/icon.png", ".claude-plugin/icon.jpg"))
            if not value:
                # An icon already in .claude-plugin/ needs no field.
                candidates = () if has_default else ICON_CANDIDATES
            elif isinstance(value, str) and value.startswith("./") and ".." not in value.split("/"):
                candidates = (value[2:],)
            else:
                candidates = ()
            for cand in candidates:
                if cand not in entries:
                    continue
                img = _read(root, entries[cand][0])
                dims = images.size(img or b"")
                if not (dims and dims[0] == dims[1] and images.is_complete(img)):
                    continue
                target = cand
                suffix = {"png": ".png", "jpeg": ".jpg"}.get(images.kind(img))
                wanted = ".claude-plugin/icon%s" % suffix if suffix else cand
                if wanted not in entries:
                    entries[wanted] = (entries[cand][0], None)
                    changes.append("copied %s to %s" % (cand, wanted))
                    target = wanted
                elif _read(root, entries[wanted][0]) == img:
                    target = wanted
                if value and value != "./" + target:
                    manifest["icon"] = "./" + target
                    changes.append("set icon to ./%s in plugin.json" % target)
                    changed = True
                break
            hooks = manifest.get("hooks")
            if isinstance(hooks, str) and hooks.lstrip("./") == "hooks/hooks.json":
                del manifest["hooks"]
                changes.append("removed the hooks entry that named hooks/hooks.json")
                changed = True
            elif isinstance(hooks, list):
                kept = [h for h in hooks if not (isinstance(h, str) and h.lstrip("./") == "hooks/hooks.json")]
                if len(kept) != len(hooks):
                    if kept:
                        manifest["hooks"] = kept
                    else:
                        del manifest["hooks"]
                    changes.append("removed hooks/hooks.json from the hooks list")
                    changed = True
            if changed:
                entries[mpath] = (src, _json_bytes(manifest))
    return entries, changes, manifest


def write_copy(root, dest, skipped=None):
    """Write the fixed copy to dest, a folder that must not exist yet. Returns the list of changes.

    The path of each file that could not be read, and so is not in the copy, is added to skipped.
    """
    root = os.path.abspath(root)
    entries, changes, _ = plan(root)
    dest = safe_write.make_new_folder(dest, read_only=[root])
    for target in sorted(entries):
        src, data = entries[target]
        if data is None:
            data = _read(root, src)
            if data is None:
                changes.append("could not read %s; left it out" % src)
                if skipped is not None:
                    skipped.append(src)
                continue
        folder = os.path.dirname(target)
        if folder:
            safe_write.make_subfolders(dest, folder)
        mode = None
        try:
            st = os.lstat(os.path.join(root, *src.split("/")))
            if st.st_mode & stat.S_IXUSR:
                mode = 0o755
        except OSError:
            pass
        safe_write.write_bytes(os.path.join(dest, *target.split("/")), data,
                               inputs=[os.path.join(root, *src.split("/"))], read_only=[root], mode=mode)
    if not changes:
        changes.append("nothing could be fixed automatically; the copy matches the original")
    return changes
