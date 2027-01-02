"""The machine-readable result: versions, verdicts, eligibility and finding ids. Standard library only.

SCHEMA_VERSION is the shape of the JSON. A new field raises the second number; removing or
renaming one, or changing its type, raises the first. RULESET_VERSION changes with the rules.
"""
import hashlib
import unicodedata

from .. import __version__
from .redact import redact

SCHEMA_VERSION = "1.1"
RULESET_VERSION = "2027.01.02.2"

# "passed" means the local checks passed. It says nothing about the publisher or the review.
BY_EXIT_CODE = {0: "passed", 1: "held", 2: "blocked", 3: "not_run", 4: "incomplete"}

ELIGIBILITY_REASON = ("SubmitReady checks files only. It has no evidence about the publisher's account, plan, "
                      "role or verification, and a passing result is not a promise of approval.")

def assign_ids(findings):
    """An id from the rule, the path inside the plugin and the rule's own key. No wording goes in.

    Nothing from outside the plugin goes in either, so the same plugin gives the same ids anywhere.
    A finding about several files leaves the path out. Findings that share all three are numbered.
    """
    seen = {}
    for f in findings:
        path = "" if f.group else unicodedata.normalize("NFC", f.path or "")
        parts = (f.rule.id, path, unicodedata.normalize("NFC", f.key))
        digest = hashlib.sha256("\0".join(parts).encode("utf-8", "surrogatepass")).hexdigest()[:12]
        base = "%s-%s" % (f.rule.id, digest)
        seen[base] = seen.get(base, 0) + 1
        f.id = base if seen[base] == 1 else "%s-%d" % (base, seen[base])


def eligibility():
    return {"status": "unknown", "reason": ELIGIBILITY_REASON}


def envelope():
    return {"schema_version": SCHEMA_VERSION, "tool_version": __version__, "ruleset_version": RULESET_VERSION}


def error(message, target):
    """The JSON for a run that could not check anything."""
    data = envelope()
    data.update({"target": target, "error": message, "exit_code": 3, "technical_verdict": BY_EXIT_CODE[3],
                 "eligibility": eligibility(), "verdict": "Not checked: %s" % message})
    return data


def summary(counts):
    return {"total": counts["total"], "passed": counts["passed"], "failed": counts["failed"],
            "skipped": counts["not_applicable"], "incomplete": counts["not_checked"] + counts["error"],
            "manual": counts["manual"]}


def document(result, manifest, verified):
    """The result's own fields with the contract's added."""
    name = version = None
    if manifest:
        name = redact(manifest.get("name")) if isinstance(manifest.get("name"), str) else None
        version = redact(manifest.get("version")) if isinstance(manifest.get("version"), str) else None
    data = envelope()
    data.update(result.as_dict())
    shown = redact(result.root)
    note = "Run this again after changing the files. It does not replace the portal's Validate."
    if shown != result.root:
        note += " The path is masked because part of it looks like a credential: use your own path."
    command = ["submitready", "check", shown, "--target", result.target]
    data.update({
        "target": result.target,
        "package": {"path": shown, "name": name, "version": version, "files": result.file_count},
        "technical_verdict": BY_EXIT_CODE[result.exit_code()],
        "eligibility": eligibility(),
        # What the caller told SubmitReady. Not checked, and not evidence of eligibility.
        "assumptions": [{"name": "verified_status", "stated_by": "caller"}] if verified else [],
        "summary": summary(result.check_counts()),
        "revalidate": {"command": command + (["--verified"] if verified else [])
                       + (["--strict-freshness"] if result.freshness.strict else []), "note": note},
    })
    return data
