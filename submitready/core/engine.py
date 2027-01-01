"""The submitready rule engine. Standard library only.

A rule has an id, a title, a default result, the page it comes from, the
date that page was read, and a fix step. Its check function looks at a
Context and yields findings. The engine runs every registered rule, gives
each one a status, and sorts the findings from most to least serious.

A status says how far a check ran; a finding's result says how serious the
problem is. A check that crashed or could not read what it needs is never
counted as passed.
"""
import os
import re
import traceback

from . import contract
from . import layout
from .context import Context
from .redact import mask, redact  # noqa: F401  (rules import mask from here)

CHECKED = "2026-12-31"

# Results, most serious first. The words match the portal's report.
SEVERITIES = ("stops", "block", "refused", "hold", "warning", "note")
LABELS = {
    "stops": "Validation stops",
    "block": "Blocks",
    "refused": "Will be refused",
    "hold": "Held for review",
    "warning": "Warning",
    "note": "Note",
}
RANK = {s: i for i, s in enumerate(SEVERITIES)}
# Every rule that runs ends with exactly one of these. No rule is "manual" yet.
STATUSES = ("passed", "failed", "not_applicable", "not_checked", "error", "manual")
INCOMPLETE = ("not_checked", "error")

SRC_CHECKLIST = "https://claude.com/docs/plugins/pre-submission-checklist"
SRC_MANIFEST = "https://code.claude.com/docs/en/plugins/manifest-reference"
SRC_BUILD = "https://claude.com/docs/plugins/build"
SRC_ORG_SYNC = "https://claude.com/docs/plugins/org-sync"
SRC_VERIFIED_ISSUE = "https://github.com/anthropics/claude-plugins-official/issues/7024"
SRC_HOUSE = "submitready house rule"
SRC_VALIDATE = "developer portal Validate report"
# What kind of evidence stands behind a rule, by its source.
EVIDENCE = {
    SRC_CHECKLIST: "official_documentation",
    SRC_MANIFEST: "official_documentation",
    SRC_BUILD: "official_documentation",
    SRC_ORG_SYNC: "official_documentation",
    SRC_VALIDATE: "portal_observed",
    SRC_VERIFIED_ISSUE: "community_report",
    SRC_HOUSE: "submitready_rule",
}


class Rule:
    def __init__(self, rule_id, title, severity, source, fix, check, checked=CHECKED, applies=None):
        if severity not in RANK:
            raise ValueError("unknown result %r for rule %s" % (severity, rule_id))
        self.id = rule_id
        self.title = title
        self.severity = severity
        self.source = source
        self.fix = fix
        self.check = check
        self.checked = checked
        self.applies = applies


class Finding:
    def __init__(self, rule, severity, path, detail, line=None, key=None, basis=None):
        self.rule = rule
        self.severity = severity
        self.path = path
        self.detail = detail
        self.line = line  # only when the rule knows it
        self.key = key  # what tells this finding apart, when the detail's wording can vary
        # Where this one finding comes from, when it is not the rule's source: a SubmitReady opinion
        # inside a rule from the documentation must not be reported as the documentation's.
        self.basis = basis or rule.source
        self.id = None

    def as_dict(self):
        evidence = EVIDENCE.get(self.basis, "unknown")
        return {
            "id": self.id,
            "severity": self.severity,
            "line": self.line,
            "evidence_type": evidence,
            "official_source": self.basis if evidence == "official_documentation" else None,
            "confidence": None,  # no rule states one yet
            "remediation": {"action": contract.action(self.rule.id), "automatic": AUTOMATIC.get(self.rule.id, "no")},
            "rule": self.rule.id,
            "title": self.rule.title,
            "result": self.severity,
            "label": LABELS[self.severity],
            "path": self.path,
            "detail": self.detail,
            "fix": self.rule.fix,
            "source": self.rule.source,
            "checked": self.rule.checked,
        }


REGISTRY = {}
# Which rules the fixed copy settles: "yes" always, "conditional" in some cases. fixcopy.py does the work.
AUTOMATIC = {"L04": "yes", "L31": "yes", "L03": "conditional", "L08": "conditional", "L09": "conditional",
             "L17": "conditional", "L27": "conditional"}


def rule(rule_id, title, severity, source, fix, applies=None):
    """Decorator that registers a check function as a rule.

    applies, if given, takes the Context and says whether the rule has anything to look at.
    """
    def wrap(func):
        if rule_id in REGISTRY:
            raise ValueError("rule %s is registered twice" % rule_id)
        REGISTRY[rule_id] = Rule(rule_id, title, severity, source, fix, func, applies=applies)
        return func
    return wrap


class Options:
    def __init__(self, verified=False):
        # True when the publishing organization has Verified status in the developer portal.
        self.verified = verified


class Result:
    def __init__(self, root, findings, file_count, rules_run, checks=(), problems=()):
        self.root = root
        self.findings = findings
        self.file_count = file_count
        self.rules_run = rules_run
        self.checks = list(checks)
        self.problems = list(problems)
        self.target = "claude"
        self.ignored = False  # Git ignores the whole folder

    def worst(self):
        return self.findings[0].severity if self.findings else None

    def incomplete(self):
        return [c for c in self.checks if c["status"] in INCOMPLETE]

    def unreadable(self):
        return [p for p in self.problems if p["state"] == "unreadable"]

    def carry_over(self, original, left_out=()):
        """Keep what was not checked in the original: a copy made from it can't make that good."""
        have = {p["path"] for p in self.unreadable()}
        for path in [p["path"] for p in original.unreadable()] + list(left_out):
            if path not in have:
                have.add(path)
                reason = "could not be read in the original" if path.startswith("../") else "left out of the fixed copy"
                self.problems.append({"path": path, "state": "unreadable", "reason": reason})
        missed = {c["rule"]: c for c in original.incomplete()}
        for check in self.checks:
            before = missed.get(check["rule"])
            if before and check["status"] not in INCOMPLETE:
                check["status"] = before["status"]
                check["reason"] = "in the original: %s" % before["reason"]

    def exit_code(self):
        """2 something blocks, stops or will be refused; else 1 a hold; else 4 incomplete; else 0."""
        worst = self.worst()
        if worst in ("stops", "block", "refused"):
            return 2
        if worst == "hold":
            return 1
        if self.incomplete() or self.unreadable() or self.ignored:
            return 4
        return 0

    def check_counts(self):
        counts = {s: 0 for s in STATUSES}
        for check in self.checks:
            counts[check["status"]] += 1
        counts["total"] = len(self.checks)
        return counts

    def as_dict(self):
        return {
            "plugin": redact(self.root),
            "files": self.file_count,
            "rules": self.rules_run,
            "checked": CHECKED,
            "findings": [f.as_dict() for f in self.findings],
            "exit_code": self.exit_code(),
            "check_counts": self.check_counts(),
            "checks": self.checks,
            "problems": self.problems,
        }


def where(exc):
    """The kind of error and the line it came from. The message is left out: it can repeat file content."""
    frames = traceback.extract_tb(exc.__traceback__)
    if not frames:
        return type(exc).__name__
    folder, name = os.path.split(frames[-1].filename)  # core/layout.py and rules/layout.py share a name
    return "%s at %s/%s line %d" % (type(exc).__name__, os.path.basename(folder), name, frames[-1].lineno)


class UnknownResult(ValueError):
    """A rule used a result word that does not exist: a mistake in the rule, not in the plugin."""


def _finding(r, item):
    if isinstance(item, str):
        item = (item,)
    detail = item[0]
    path = item[1] if len(item) > 1 else None
    severity = item[2] if len(item) > 2 and item[2] else r.severity
    if severity not in RANK:
        raise UnknownResult("rule %s gave unknown result %r" % (r.id, severity))
    line = item[3] if len(item) > 3 else None
    key = item[4] if len(item) > 4 else None
    basis = item[5] if len(item) > 5 else None
    return Finding(r, severity, redact(path), redact(str(detail)), line, key, basis)


def _run_rule(ctx, r):
    """(findings, status, reason) for one rule."""
    ctx.begin()
    for path, reason in ctx.layout.unreadable:
        ctx.incomplete("could not list %s" % path)
    found, crashed, applies = [], None, True
    try:
        if r.applies is not None and not r.applies(ctx):
            applies = False
        else:
            # One at a time, so findings made before a crash are kept.
            for item in r.check(ctx) or ():
                found.append(_finding(r, item))
    except UnknownResult:
        ctx.end()
        raise
    except Exception as exc:  # a rule that trips on an odd plugin must not hide the other findings
        crashed = where(exc)
        found.append(Finding(r, "warning", None,
                             "this rule could not finish (%s); check this part by hand" % crashed, key="crashed",
                             basis=SRC_HOUSE))
    reasons = ctx.end()
    if crashed:
        return found, "error", crashed
    if reasons:
        shown = "; ".join(reasons[:3]) + (" and %d more" % (len(reasons) - 3) if len(reasons) > 3 else "")
        return found, "not_checked", redact(shown)
    if not applies:
        return found, "not_applicable", None
    if any(f.severity != "note" for f in found):
        return found, "failed", None
    return found, "passed", None


def run(root, options=None, rules=None, walk=False):
    options = options or Options()
    lay = layout.read_layout(root, walk)
    ctx = Context(lay, options)
    if rules is None:
        rules = REGISTRY.values()
    chosen = sorted(rules, key=lambda r: r.id)
    findings, checks = [], []
    seen = set()
    for r in chosen:
        found, status, reason = _run_rule(ctx, r)
        checks.append({"rule": r.id, "status": status, "reason": reason})
        for f in found:
            key = (r.id, f.path, f.detail)
            if key not in seen:
                seen.add(key)
                findings.append(f)
    findings.sort(key=lambda f: (RANK[f.severity], f.rule.id, f.path or ""))
    contract.assign_ids(findings)
    for path, reason in lay.unreadable:
        ctx.problem(path, "unreadable", reason)
    if lay.ignored:
        ctx.problem(".", "excluded", "Git ignores this folder: its files were read from disk, and the repository "
                    "would not hold them")
    problems = [{"path": redact(path), "state": state, "reason": redact(reason)}
                for (path, state), reason in sorted(ctx.problems.items())]
    result = Result(lay.root, findings, len(lay.files), len(chosen), checks, problems)
    result.ignored = lay.ignored
    return result


# Small helpers shared by rule modules.

def strip_code(md):
    md = re.sub(r"```.*?```", " ", md, flags=re.S)
    md = re.sub(r"~~~.*?~~~", " ", md, flags=re.S)
    return re.sub(r"`[^`\n]*`", " ", md)


def code_parts(md):
    """The code blocks and code spans of a Markdown text, joined by new lines."""
    blocks = re.findall(r"```.*?```", md, flags=re.S) + re.findall(r"~~~.*?~~~", md, flags=re.S)
    rest = re.sub(r"```.*?```|~~~.*?~~~", " ", md, flags=re.S)
    spans = re.findall(r"`([^`\n]*)`", rest)
    bang = re.findall(r"!`([^`\n]*)`", md)
    return "\n".join(blocks + spans + bang)
