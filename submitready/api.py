"""The Python API. The command line goes through here too, so both give the same findings.

    from submitready import api

    report = api.check("path/to/plugin")
    report.exit_code            # 0, 1, 2 or 4; see core/contract.py
    report.technical_verdict    # "passed", "held", "blocked" or "incomplete"
    report.data["findings"]     # the same dicts the JSON output holds

Nothing here prints, asks a question, runs the plugin or changes it. InputError means that
nothing could be checked (the command line's exit code 3). Standard library only.
"""
import importlib.resources
import json
import os

from .core import contract, engine, evidence, fixcopy, layout, safe_write
from .core import report as reports
from .core.redact import redact
from .rules import load as _load_rules

TARGETS = ("claude",)


class InputError(Exception):
    """Nothing could be checked. The message is safe to show: credentials are masked."""

    exit_code = 3


class UnsupportedTarget(InputError):
    """No adapter for this platform has been written."""


class Report:
    """The result of one check."""

    def __init__(self, result, manifest, verified, changes, original, source, notes):
        self._result = result
        self._manifest = manifest
        self._verified = verified
        self._changes = changes
        self.original = original  # with fix_to: the source folder's own verdict, else None
        self.source = source  # the folder that was given, after finding the plugin in it
        self.notes = notes  # things worth telling a person, such as which folder was picked

    def write(self, path, fmt="md", replace=False, eligibility=False):
        """Write the report to a file. Never inside the checked plugin or its fixed copy."""
        protected = [self.source, self._result.root]
        try:
            safe_write.write_text(os.fspath(path), self.render(fmt, eligibility), read_only=protected,
                                  replace_ok=replace)
        except (OSError, safe_write.RefusedWrite) as exc:
            raise InputError(redact("error: %s" % exc)) from None

    @property
    def exit_code(self):
        return self._result.exit_code()

    @property
    def technical_verdict(self):
        return contract.BY_EXIT_CODE[self.exit_code]

    @property
    def verdict(self):
        return reports.verdict(self._result)

    @property
    def data(self):
        return json.loads(self.to_json())

    @property
    def findings(self):
        return self.data["findings"]

    def to_json(self):
        return self.render("json")

    def render(self, fmt="md", eligibility=False):
        """The report as "md", "text" or "json". eligibility adds the eligibility line to md and text."""
        extra = {}
        if fmt == "json":
            extra = {"verified": self._verified, "original": self.original}
        elif self.original is not None:
            extra["original"] = self.original
        if eligibility and fmt != "json":
            extra["eligibility"] = True
        text = reports.FORMATS[fmt](self._result, self._manifest, self._changes, **extra)
        # A plugin can hold half of a surrogate pair, which no UTF-8 file or console takes.
        return text.encode("utf-8", "replace").decode("utf-8")


def _pick_plugin(path, notes):
    """The plugin folder to check. ValueError lists the choices when there are several."""
    path = os.path.abspath(path)
    if os.path.isfile(os.path.join(path, layout.MANIFEST)):
        return path
    failed = []
    found = layout.find_plugins(path, failed=failed)
    notes.extend("could not look for plugins in %s" % folder for folder in failed)
    if len(found) == 1:
        notes.append("found the plugin in %s" % os.path.relpath(found[0], path))
        return found[0]
    if len(found) > 1:
        names = "\n".join("  %s" % os.path.relpath(f, path) for f in found)
        raise ValueError("Pick one plugin first. This folder holds %d plugins:\n%s" % (len(found), names))
    return path


def _check(path, options, fix_to, notes, out, replace):
    _load_rules()
    try:
        root = _pick_plugin(path, notes)
    except ValueError as exc:
        raise InputError(redact(str(exc))) from None
    if out is not None:
        # Before the copy is made, so that a refused run leaves nothing behind.
        safe_write.check_target(out, read_only=[root] + ([fix_to] if fix_to else []), replace_ok=replace)
    result = engine.run(root, options)
    changes = original = None
    if fix_to:
        before = result
        original = reports.original_summary(before)
        skipped = []
        changes = fixcopy.write_copy(root, fix_to, skipped)
        result = engine.run(os.path.abspath(fix_to), options, walk=True)
        result.carry_over(before, [redact(s) for s in skipped])
        changes.append("the fixed copy has %d finding%s left (the original had %d)" % (
            len(result.findings), "" if len(result.findings) == 1 else "s", len(before.findings)))
        changes = [redact(c) for c in changes]
    manifest = engine.Context(layout.read_layout(result.root, walk=bool(fix_to)), options).manifest
    notes[:] = [redact(n) for n in notes]
    return Report(result, manifest, options.verified, changes, original, root, notes)


def check(path=".", target="claude", verified=False, fix_to=None, report_path=None, replace=False,
          as_of=None, review_days=None, strict_freshness=False):
    """Check a plugin folder, or a repository that holds one plugin, and return a Report.

    verified: the caller states that the publishing organization has Verified status.
    fix_to: a folder that does not exist yet; a fixed copy is written there and checked.
    as_of (a date or "YYYY-MM-DD"), review_days ({"policy": 30, ...}), strict_freshness: when a source
    counts as stale, and whether that stops a pass. See core/evidence.py.
    report_path, replace: where Report.write() will be asked to write, so that a place it would
    refuse is refused before any copy is made.
    """
    if target not in TARGETS:
        raise UnsupportedTarget(redact("target %r is not supported yet; supported: %s" % (target, ", ".join(TARGETS))))
    try:
        path = os.fspath(path)
        fix_to = None if fix_to is None else os.fspath(fix_to)
        out = None if report_path is None else os.fspath(report_path)
        try:
            options = engine.Options(verified, as_of, review_days, strict_freshness)
        except ValueError as exc:
            raise InputError(redact("error: %s" % exc)) from None
        return _check(path, options, fix_to, [], out, replace)
    except InputError:
        raise
    except (OSError, safe_write.RefusedWrite) as exc:
        raise InputError(redact("error: %s" % exc)) from None
    except Exception as exc:  # Python would exit 1, which means "held for review" here
        raise InputError("error: submitready failed (%s)" % engine.where(exc)) from None


def list_rules():
    """Every rule with its metadata, as dicts, in id order."""
    rules = []
    for r in sorted(_load_rules().values(), key=lambda r: r.id):
        meta = r.meta or {}
        links = r.links()
        first = evidence.source(links[0].source)
        rules.append({
            "id": r.id, "title": r.title, "severity": r.severity, "source": r.source,
            "evidence_type": evidence.LEGACY_TYPE[evidence.kind_of(links[0])], "last_verified": r.checked,
            "fix": r.fix,
            "remediation": {"action": meta.get("action", "review"), "automatic": meta.get("automatic", "no")},
            "platform": first.platform if first.platform != "submitready" else "claude",
            "category": meta.get("category"), "description": meta.get("description"),
            "publisher_level": meta.get("publisher"), "effect": meta.get("effect"),
            "verified_publisher_effect": meta.get("verified_effect") or None, "manifest_versions": meta.get("manifest_versions"),
            "confidence": r.confidence,
            "evidence": [{"source_id": evidence.source(x.source).id, "type": evidence.kind_of(x),
                          "url": evidence.source(x.source).url, "conflicts": x.conflicts} for x in links],
            "conflicts": meta.get("conflicts") or None, "notes": meta.get("notes") or None,
            "tests": {"passing": meta.get("passing_test"), "failing": meta.get("failing_test")}})
    return rules


def versions():
    return dict(contract.envelope(), targets=list(TARGETS))


def report_schema():
    """The JSON Schema of the report and of the error output."""
    text = importlib.resources.files("submitready.schema").joinpath("report.schema.json").read_text(encoding="utf-8")
    return json.loads(text)
