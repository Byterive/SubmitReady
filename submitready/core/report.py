"""Turn a submitready result into a Markdown, plain-text or JSON report. Standard library only."""
import json

from . import contract
from . import evidence
from .engine import CHECKED, LABELS, SEVERITIES
from .redact import redact


def _cell(text):
    return str(text or "").replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").strip()


def counts(result):
    c = {s: 0 for s in SEVERITIES}
    for f in result.findings:
        c[f.severity] += 1
    return c


def gaps(result):
    """What was not covered: "" when everything was."""
    if result.ignored:
        return "Git ignores this folder and the repository would not hold its files"
    n = len(result.incomplete())
    if n:
        return "%d check%s could not run to the end" % (n, "" if n == 1 else "s")
    n = len(result.unreadable())
    if n:
        return "%d file%s could not be read" % (n, "" if n == 1 else "s")
    if result.freshness.strict:
        n = len(result.stale_sources())
        if n:
            return "%d source%s past the review date and --strict-freshness is set" % (n, " is" if n == 1 else "s are")
    return ""


def verdict(result):
    c = counts(result)
    stop = c["stops"] + c["block"]
    missed = gaps(result)
    also = " Also, %s." % missed if missed else ""
    if stop:
        return "Not ready: fix the %d finding%s marked Validation stops or Blocks, then check again." % (
            stop, "" if stop == 1 else "s") + also
    if c["refused"]:
        return "Not ready: the portal would let you submit, but the scan would refuse this version." + also
    if c["hold"] and missed:
        return "Not verified: %s, so this is not a pass. There %s also %d hold%s to check." % (
            missed, "is" if c["hold"] == 1 else "are", c["hold"], "" if c["hold"] == 1 else "s")
    if c["hold"]:
        # SubmitReady's own holds say nothing about what the directory will do.
        own = sum(1 for f in result.findings
                  if f.severity == "hold" and evidence.kind_of(f.links()[0]) == "byterive_recommendation")
        theirs = c["hold"] - own
        if not theirs:
            return "SubmitReady holds %d item%s for you to check before you submit." % (own, "" if own == 1 else "s")
        text = "Can be submitted, but a reviewer will read it first (%d hold%s)." % (theirs, "" if theirs == 1 else "s")
        if own:
            text += " SubmitReady also holds %d item%s for you to check." % (own, "" if own == 1 else "s")
        return text
    if missed:
        return "Not verified: %s, so this is not a pass." % missed
    return "Ready to validate in the portal: nothing blocks or holds."


def _not_checked(result):
    """(what, status, why) for each check and file that was not covered."""
    rows = [(c["rule"], c["status"], c["reason"]) for c in result.incomplete()]
    # Environment files are left unread on purpose; rule L31 lists them.
    rows += [(p["path"], p["state"], p["reason"]) for p in result.problems if p["state"] != "excluded"]
    return rows


def _source_lines(result):
    """What the findings rest on, and apart from that, what disagrees with them."""
    support, against = set(), {}
    for f in result.findings:
        for link in f.links():
            ref = evidence.source(link.source).ref or "unknown"
            if link.conflicts:
                against.setdefault(ref, set()).add(f.rule.id)
            else:
                support.add(ref)
    return (["- %s" % ref for ref in sorted(support)]
            + ["- Disagrees with the result of %s: %s" % (", ".join(sorted(ids)), ref)
               for ref, ids in sorted(against.items())])


def _stale_lines(result):
    """One line for each source past its review date."""
    return ["%s, last read %s, was due %s: %s" % (s["source_id"], s["last_checked"] or "never",
                                                  s["due"] or "at once", ", ".join(s["rules"]))
            for s in result.stale_sources()]


def _name(manifest):
    if not manifest:
        return "this plugin"
    name = manifest.get("displayName") or manifest.get("name") or "this plugin"
    version = manifest.get("version")
    return redact("%s %s" % (name, version) if version else str(name))


ELIGIBILITY_LINE = "Publishing eligibility: unknown. SubmitReady checks files only."


def markdown(result, manifest=None, changes=None, original=None, eligibility=False):
    c = counts(result)
    lines = ["# submitready report for %s" % _cell(_name(manifest)), ""]
    lines.append("Checked %d files in `%s` against the plugin directory rules read on %s." % (
        result.file_count, redact(result.root), CHECKED))
    lines.append("")
    if original is None:
        lines.append("**%s**" % verdict(result))
    else:
        lines.append("**Original folder:** %s" % original["verdict"])
        lines.append("")
        lines.append("**Fixed copy:** %s" % verdict(result))
        lines.append("")
        lines.append("The findings and the exit code below are the fixed copy's.")
    lines.append("")
    if eligibility:
        lines.append(ELIGIBILITY_LINE)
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
    rows = _not_checked(result)
    if rows:
        lines.append("## Not checked")
        lines.append("")
        lines.append("These are not passes. Check them by hand, or remove the cause and run again.")
        lines.append("")
        lines.append("| Rule or file | Status | Why |")
        lines.append("| - | - | - |")
        for what, status, why in rows:
            lines.append("| %s | %s | %s |" % (_cell(what), status, _cell(why)))
        lines.append("")
    if changes:
        lines.append("## Fixed copy")
        lines.append("")
        for change in changes:
            lines.append("- %s" % change)
        lines.append("")
    stale = _stale_lines(result)
    if stale:
        lines.append("## Stale evidence")
        lines.append("")
        lines.append("Past SubmitReady's own review date, as of %s. The rules may be out of date." %
                     result.freshness.as_of.isoformat())
        lines.append("")
        lines += ["- %s" % line for line in stale]
        lines.append("")
    sources = _source_lines(result)
    if sources:
        lines.append("## Sources")
        lines.append("")
        lines += sources
        lines.append("")
    lines.append("This is a local copy of the directory's checks. The portal's Validate button has the final word, "
                 "and the security scan after you submit is not covered.")
    return "\n".join(lines) + "\n"


def text(result, manifest=None, changes=None, original=None, eligibility=False):
    lines = ["submitready: %s" % _name(manifest),
             "Checked %d files in %s" % (result.file_count, redact(result.root))]
    if original is None:
        lines.append(verdict(result))
    else:
        lines += ["original folder: %s" % original["verdict"], "fixed copy: %s" % verdict(result),
                  "The findings and the exit code are the fixed copy's."]
    if eligibility:
        lines.append(ELIGIBILITY_LINE)
    for f in result.findings:
        lines.append("%-17s %s %-40s %s" % (LABELS[f.severity], f.rule.id, (f.path or "plugin")[:40], f.detail))
        lines.append("%17s     fix: %s" % ("", f.rule.fix))
    for what, status, why in _not_checked(result):
        lines.append("not checked: %s (%s): %s" % (what, status, why))
    for change in changes or ():
        lines.append("fixed copy: %s" % change)
    for line in _stale_lines(result):
        lines.append("stale evidence: %s" % line)
    return "\n".join(lines) + "\n"


def original_summary(result):
    """What the source folder got, kept apart from what the fixed copy gets."""
    return {"path": redact(result.root), "verdict": verdict(result),
            "technical_verdict": contract.BY_EXIT_CODE[result.exit_code()], "exit_code": result.exit_code(),
            "findings": len(result.findings), "summary": contract.summary(result.check_counts())}


def as_json(result, manifest=None, changes=None, verified=False, original=None):
    data = contract.document(result, manifest, verified)
    data["verdict"] = verdict(result)
    if changes is not None:
        data["fixed_copy"] = changes
    if original is not None:
        data["original"] = original
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


FORMATS = {"md": markdown, "text": text, "json": as_json}
