"""What a rule rests on: sources, evidence links, confidence and freshness. Standard library only.

A source is a page or an observation that was read on a known day. A link ties a rule, or one
finding, to a source and says what kind of evidence that is. Nothing here goes online: a source's
date changes only when a person reads it again and edits sources.py.
"""
import collections
import datetime

from .sources import SOURCES, Source

TYPES = ("official", "portal_observed", "community", "byterive_recommendation", "inferred", "unknown")
# See docs/json-contract.md for what earns each one.
CONFIDENCE = ("high", "medium", "low", "unknown")
# The words "evidence_type" used before schema 1.1, which the field keeps.
LEGACY_TYPE = {"official": "official_documentation", "portal_observed": "portal_observed",
               "community": "community_report", "byterive_recommendation": "submitready_rule",
               "inferred": "submitready_rule", "unknown": "unknown"}
# Days before a source is due for another reading. SubmitReady's own maintenance choice,
# not a marketplace requirement. "internal" sources are our own and never go stale.
REVIEW_DAYS = {"policy": 30, "technical": 90, "format": 180}

# source: a source's ref. type and confidence: None means the source's type and the rule's confidence.
# conflicts: this source does not agree with the rule's result, so it is not shown as support for it.
Basis = collections.namedtuple("Basis", "source type confidence conflicts")
Basis.__new__.__defaults__ = (None, None, False)

_BY_ID = {s.id: s for s in SOURCES}
_BY_REF = {s.ref: s for s in SOURCES}
UNKNOWN_SOURCE = Source("UNKNOWN", "unknown", None, None, "unknown source", "unknown", "policy", None, None, "")


def source(ref_or_id):
    return _BY_REF.get(ref_or_id) or _BY_ID.get(ref_or_id) or UNKNOWN_SOURCE


def known(ref_or_id):
    return source(ref_or_id) is not UNKNOWN_SOURCE


def basis(value):
    """A Basis from a Basis or from a source's ref."""
    return value if isinstance(value, Basis) else Basis(value)


def kind_of(link):
    """The link's evidence type."""
    return link.type or source(link.source).type


def today():
    return datetime.date.today()


class Freshness:
    """The day a run is judged on, the review intervals, and whether staleness counts."""

    def __init__(self, as_of=None, review_days=None, strict=False):
        days = dict(REVIEW_DAYS)
        for kind, value in (review_days or {}).items():
            if kind not in REVIEW_DAYS or not isinstance(value, int) or value < 0:
                raise ValueError("review days are %s, each a number of days" % ", ".join(sorted(REVIEW_DAYS)))
            days[kind] = value
        if isinstance(as_of, str):
            as_of = datetime.datetime.strptime(as_of, "%Y-%m-%d").date()
        self.as_of = as_of or today()
        self.review_days = days
        self.overridden = set(review_days or ())
        self.strict = strict

    def interval(self, src):
        """Days for this source, or None if it never goes stale."""
        if src.kind == "internal":
            return None
        if src.interval is not None and src.kind not in self.overridden:
            return src.interval
        return self.review_days[src.kind]

    def due(self, src):
        """The last day the source still counts as fresh, or None."""
        days = self.interval(src)
        if days is None or src.checked is None:
            return None
        return datetime.date.fromisoformat(src.checked) + datetime.timedelta(days=days)

    def stale(self, src):
        if src.kind == "internal":
            return False
        due = self.due(src)
        return due is None or self.as_of > due  # never read counts as stale


def link_dict(link, freshness):
    src = source(link.source)
    return {"source_id": src.id, "type": kind_of(link), "url": src.url, "conflicts": link.conflicts,
            "last_checked": src.checked, "stale": freshness.stale(src)}


FIELDS = ("category", "description", "confidence", "verified", "action", "automatic", "publisher",
          "manifest_versions", "passing_test", "failing_test", "effect")
CATEGORIES = ("layout", "manifest", "documentation", "files", "hooks", "mcp", "packages", "credentials",
              "disclosure", "policy", "configuration")
ACTION_WORDS = ("add", "edit", "remove", "move", "rename", "replace", "review")
AUTOMATIC_WORDS = ("yes", "conditional", "no")
PUBLISHERS = ("all", "not_verified")
# What goes wrong: the directory refuses or holds it, Claude Code does not load or run it, or both.
EFFECTS = ("submission", "runtime", "both")


def metadata_problems(rules):
    """What is wrong or missing in the rules' metadata, as sentences. Empty when all is well."""
    problems = []
    for r in sorted(rules, key=lambda r: r.id):
        meta = r.meta
        if not meta:
            problems.append("%s has no metadata" % r.id)
            continue
        for field in FIELDS:
            if not meta.get(field):
                problems.append("%s has no %s" % (r.id, field))
        for field, allowed in (("category", CATEGORIES), ("confidence", CONFIDENCE), ("action", ACTION_WORDS),
                               ("automatic", AUTOMATIC_WORDS), ("publisher", PUBLISHERS),
                               ("effect", EFFECTS)):
            if meta.get(field) and meta[field] not in allowed:
                problems.append("%s has an unknown %s: %s" % (r.id, field, meta[field]))
        for link in r.links():
            if not known(link.source):
                problems.append("%s names a source that is not registered: %s" % (r.id, link.source))
            if link.type is not None and link.type not in TYPES:
                problems.append("%s has an unknown evidence type: %s" % (r.id, link.type))
        if bool(meta.get("conflicts")) != any(x.conflicts for x in r.links()):
            problems.append("%s must say what conflicts and mark the source that does" % r.id)
        if meta.get("publisher") == "not_verified" and not meta.get("verified_effect"):
            problems.append("%s does not say what a Verified publisher gets" % r.id)
        if meta.get("conflicts") and meta.get("confidence") == "high":
            problems.append("%s has conflicting evidence, which rules out high confidence" % r.id)
        if meta.get("confidence") == "high" and all(kind_of(x) in ("community", "inferred", "unknown")
                                                    for x in r.links()):
            problems.append("%s cannot be high on this evidence alone" % r.id)
    return problems


def rules_by_source(rules):
    """source id -> the ids of the rules that rest on it. Derived, so there is no second list."""
    out = {s.id: [] for s in SOURCES}
    for r in sorted(rules, key=lambda r: r.id):
        for link in r.links():
            src = source(link.source)
            if src.id in out and r.id not in out[src.id]:
                out[src.id].append(r.id)
    return out
