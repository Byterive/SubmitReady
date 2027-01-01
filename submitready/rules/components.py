"""Rules for bundled media, front matter and component files (L24-L27)."""
from ..core import images
from ..core.engine import SRC_CHECKLIST, SRC_HOUSE, SRC_VALIDATE, code_parts, found, rule
from .common import COMPONENT_DIRS, _ext, _paths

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
