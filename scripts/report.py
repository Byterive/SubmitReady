"""Turn a submitready result into a Markdown, plain-text or JSON report. Standard library only."""
import json

from engine import CHECKED, LABELS, SEVERITIES


def _cell(text):
    return str(text or "").replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").strip()


def counts(result):
    c = {s: 0 for s in SEVERITIES}
    for f in result.findings:
        c[f.severity] += 1
    return c


def verdict(result):
    c = counts(result)
    stop = c["stops"] + c["block"]
    if stop:
        return "Not ready: fix the %d finding%s marked Validation stops or Blocks, then check again." % (
            stop, "" if stop == 1 else "s")
    if c["refused"]:
        return "Not ready: the portal would let you submit, but the scan would refuse this version."
    if c["hold"]:
        return "Can be submitted, but a reviewer will read it first (%d hold%s)." % (
            c["hold"], "" if c["hold"] == 1 else "s")
    return "Ready to validate in the portal: nothing blocks or holds."


def _name(manifest):
    if not manifest:
        return "this plugin"
    name = manifest.get("displayName") or manifest.get("name") or "this plugin"
    version = manifest.get("version")
    return "%s %s" % (name, version) if version else str(name)


def markdown(result, manifest=None, changes=None):
    c = counts(result)
    lines = ["# submitready report for %s" % _cell(_name(manifest)), ""]
    lines.append("Checked %d files in `%s` against the plugin directory rules read on %s." % (
        result.file_count, result.root, CHECKED))
    lines.append("")
    lines.append("**%s**" % verdict(result))
    lines.append("")
    summary = ", ".join("%s %d" % (LABELS[s], c[s]) for s in SEVERITIES if c[s])
    lines.append("Findings: %s." % (summary or "none"))
    lines.append("")
    if result.findings:
        lines.append("| Result | Rule | Where | What we found | Fix |")
        lines.append("| - | - | - | - | - |")
        for f in result.findings:
            lines.append("| %s | %s %s | %s | %s | %s |" % (
                LABELS[f.severity], f.rule.id, _cell(f.rule.title), _cell(f.path or "plugin"),
                _cell(f.detail), _cell(f.rule.fix)))
        lines.append("")
    if changes:
        lines.append("## Fixed copy")
        lines.append("")
        for change in changes:
            lines.append("- %s" % change)
        lines.append("")
    sources = sorted({f.rule.source for f in result.findings})
    if sources:
        lines.append("## Sources")
        lines.append("")
        for s in sources:
            lines.append("- %s" % s)
        lines.append("")
    lines.append("This is a local copy of the directory's checks. The portal's Validate button has the final word, "
                 "and the security scan after you submit is not covered.")
    return "\n".join(lines) + "\n"


def text(result, manifest=None, changes=None):
    lines = ["submitready: %s" % _name(manifest), "Checked %d files in %s" % (result.file_count, result.root),
             verdict(result)]
    for f in result.findings:
        lines.append("%-17s %s %-40s %s" % (LABELS[f.severity], f.rule.id, (f.path or "plugin")[:40], f.detail))
        lines.append("%17s     fix: %s" % ("", f.rule.fix))
    for change in changes or ():
        lines.append("fixed copy: %s" % change)
    return "\n".join(lines) + "\n"


def as_json(result, manifest=None, changes=None):
    data = result.as_dict()
    data["verdict"] = verdict(result)
    if changes is not None:
        data["fixed_copy"] = changes
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


FORMATS = {"md": markdown, "text": text, "json": as_json}
