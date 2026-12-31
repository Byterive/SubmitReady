"""The submitready rule engine. Standard library only.

A rule has an id, a title, a default result, the page it comes from, the
date that page was read, and a fix step. Its check function looks at a
Context and yields findings. The engine runs every registered rule and
sorts the findings from most to least serious.
"""
import json
import re

import layout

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

SRC_CHECKLIST = "https://claude.com/docs/plugins/pre-submission-checklist"
SRC_MANIFEST = "https://code.claude.com/docs/en/plugins/manifest-reference"
SRC_BUILD = "https://claude.com/docs/plugins/build"
SRC_ORG_SYNC = "https://claude.com/docs/plugins/org-sync"
SRC_VERIFIED_ISSUE = "https://github.com/anthropics/claude-plugins-official/issues/7024"
SRC_HOUSE = "submitready house rule"
SRC_VALIDATE = "developer portal Validate report"


class Rule:
    def __init__(self, rule_id, title, severity, source, fix, check, checked=CHECKED):
        if severity not in RANK:
            raise ValueError("unknown result %r for rule %s" % (severity, rule_id))
        self.id = rule_id
        self.title = title
        self.severity = severity
        self.source = source
        self.fix = fix
        self.check = check
        self.checked = checked


class Finding:
    def __init__(self, rule, severity, path, detail):
        self.rule = rule
        self.severity = severity
        self.path = path
        self.detail = detail

    def as_dict(self):
        return {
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


def rule(rule_id, title, severity, source, fix):
    """Decorator that registers a check function as a rule."""
    def wrap(func):
        if rule_id in REGISTRY:
            raise ValueError("rule %s is registered twice" % rule_id)
        REGISTRY[rule_id] = Rule(rule_id, title, severity, source, fix, func)
        return func
    return wrap


class Options:
    def __init__(self, verified=False):
        # True when the publishing organization has Verified status in the developer portal.
        self.verified = verified


class Context:
    """Everything a rule may look at. Reading through it never changes the plugin."""

    def __init__(self, lay, options):
        self.layout = lay
        self.root = lay.root
        self.files = lay.files
        self.options = options
        self._bytes = {}
        self._manifest = None
        self._manifest_error = None
        self._manifest_read = False

    def data(self, rel):
        if rel not in self._bytes:
            try:
                self._bytes[rel] = layout.read_bytes(self.root, rel)
            except OSError:
                self._bytes[rel] = None
        return self._bytes[rel]

    def is_text(self, rel):
        data = self.data(rel)
        if data is None:
            return False
        chunk = data[:8192]
        if b"\0" in chunk:
            return False
        try:
            chunk.decode("utf-8")
        except UnicodeDecodeError as exc:
            return exc.start >= len(chunk) - 3 and len(data) > 8192
        return True

    def text(self, rel):
        """The file as text, or None if it is a link, missing or binary."""
        if not self.is_text(rel):
            return None
        return self.data(rel).decode("utf-8", "replace")

    def size(self, rel):
        try:
            return layout.file_size(self.root, rel)
        except OSError:
            return 0

    def exists(self, rel):
        return rel in self.files

    @property
    def manifest(self):
        """plugin.json as a dict, or None if missing or unreadable (see manifest_error)."""
        if not self._manifest_read:
            self._manifest_read = True
            raw = self.data(".claude-plugin/plugin.json")
            if raw is None:
                self._manifest_error = "missing"
            else:
                try:
                    value = json.loads(raw.decode("utf-8"))
                    if isinstance(value, dict):
                        self._manifest = value
                    else:
                        self._manifest_error = "plugin.json is not a JSON object"
                except (UnicodeDecodeError, ValueError) as exc:
                    self._manifest_error = str(exc)
        return self._manifest

    @property
    def manifest_error(self):
        self.manifest
        return self._manifest_error

    def json_file(self, rel):
        """(value, error) for a JSON file in the plugin."""
        raw = self.data(rel)
        if raw is None:
            return None, "missing"
        try:
            return json.loads(raw.decode("utf-8")), None
        except (UnicodeDecodeError, ValueError) as exc:
            return None, str(exc)


class Result:
    def __init__(self, root, findings, file_count, rules_run):
        self.root = root
        self.findings = findings
        self.file_count = file_count
        self.rules_run = rules_run

    def worst(self):
        return self.findings[0].severity if self.findings else None

    def exit_code(self):
        """0 nothing blocks or holds, 1 a hold, 2 something blocks, stops or will be refused."""
        worst = self.worst()
        if worst in ("stops", "block", "refused"):
            return 2
        if worst == "hold":
            return 1
        return 0

    def as_dict(self):
        return {
            "plugin": self.root,
            "files": self.file_count,
            "rules": self.rules_run,
            "checked": CHECKED,
            "findings": [f.as_dict() for f in self.findings],
        }


def run(root, options=None, rules=None):
    options = options or Options()
    lay = layout.read_layout(root)
    ctx = Context(lay, options)
    if rules is None:
        rules = REGISTRY.values()
    chosen = sorted(rules, key=lambda r: r.id)
    findings = []
    seen = set()
    for r in chosen:
        try:
            items = list(r.check(ctx) or ())
        except Exception as exc:  # a rule that trips on an odd plugin must not hide the other findings
            items = [("this rule could not finish (%s: %s); check this part by hand" % (type(exc).__name__, exc),
                      None, "warning")]
        for item in items:
            if isinstance(item, str):
                item = (item,)
            detail = item[0]
            path = item[1] if len(item) > 1 else None
            severity = item[2] if len(item) > 2 and item[2] else r.severity
            if severity not in RANK:
                raise ValueError("rule %s gave unknown result %r" % (r.id, severity))
            key = (r.id, path, detail)
            if key in seen:
                continue
            seen.add(key)
            findings.append(Finding(r, severity, path, detail))
    findings.sort(key=lambda f: (RANK[f.severity], f.rule.id, f.path or ""))
    return Result(lay.root, findings, len(lay.files), len(chosen))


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


def mask(secret):
    """Show only enough of a secret to find it again."""
    if len(secret) <= 8:
        return "*" * len(secret)
    return "%s...%s (%d characters)" % (secret[:4], "*" * 4, len(secret))
