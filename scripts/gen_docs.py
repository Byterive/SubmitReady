#!/usr/bin/env python3
"""Write the rule reference and the source registry from the code, or check copies of them.

usage: python scripts/gen_docs.py FOLDER          write rule-reference.md and source-registry.md there
       python scripts/gen_docs.py --check FOLDER  exit 1 if the copies there differ from the code

The pages are not kept in the repository: make them when you want to read them.
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from submitready import api                                  # noqa: E402
from submitready.core import contract, engine, evidence, sources  # noqa: E402


def _cell(value):
    return str(value or "").replace("|", "\\|")


def rule_reference():
    rules = api.list_rules()
    counts = collections.Counter(r["confidence"] for r in rules)
    lines = ["# Rule reference", "",
             "Made from the code, rule set %s. The metadata is in submitready/rules/catalogue.py."
             % contract.RULESET_VERSION, "",
             "%d rules. Confidence: %s." % (len(rules), ", ".join("%s %d" % (k, counts[k])
                                                                  for k in evidence.CONFIDENCE)), "",
             "| ID | Result | Category | Effect | Confidence | Publisher | Evidence (source: type) | Verified | Automatic fix |",
             "| - | - | - | - | - | - | - | - | - |"]
    for r in rules:
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["id"], engine.LABELS[r["severity"]], r["category"], r["effect"], r["confidence"], r["publisher_level"],
            ", ".join("%s: %s" % (e["source_id"], e["type"]) for e in r["evidence"]), r["last_verified"],
            r["remediation"]["automatic"]))
    lines += ["", "## Descriptions, fixes, conflicts and limits", ""]
    for r in rules:
        lines += ["### %s %s" % (r["id"], r["title"]), "", r["description"], "", "Fix: %s" % r["fix"]]
        if r["conflicts"]:
            lines.append("Sources disagree: %s" % r["conflicts"])
        if r["notes"]:
            lines.append("Limits: %s" % r["notes"])
        lines.append("")
    return "\n".join(lines)


def source_registry():
    used = evidence.rules_by_source(engine.REGISTRY.values())
    freshness = evidence.Freshness()
    lines = ["# Source registry", "", "Made from submitready/core/sources.py. The rule lists come from the rules.", ""]
    for s in sources.SOURCES:
        days = freshness.interval(s)
        lines += ["## %s: %s" % (s.id, s.title), "", "| Field | Value |", "| - | - |",
                  "| Platform | %s |" % s.platform, "| URL | %s |" % (s.url or "none (internal)"),
                  "| Evidence type | %s |" % s.type, "| Last checked | %s |" % s.checked,
                  "| Review interval | %s |" % ("never stale" if days is None else "%d days (%s), due %s"
                                                % (days, s.kind, freshness.due(s))),
                  "| Rules (%d) | %s |" % (len(used.get(s.id, ())), ", ".join(used.get(s.id, ()))),
                  "| Notes and conflicts | %s |" % _cell(s.notes or "none"), ""]
    return "\n".join(lines)


def pages():
    api.list_rules()  # loads the rules
    return {"rule-reference.md": rule_reference(), "source-registry.md": source_registry()}


def main(argv):
    check = argv[:1] == ["--check"]
    rest = argv[1:] if check else argv
    if len(rest) != 1 or rest[0].startswith("-"):
        print("usage: gen_docs.py [--check] FOLDER", file=sys.stderr)
        return 3
    folder, differ = rest[0], []
    if not check:
        os.makedirs(folder, exist_ok=True)
    for name, text in pages().items():
        path = os.path.join(folder, name)
        if check:
            try:
                with open(path, encoding="utf-8") as fh:
                    same = fh.read() == text
            except OSError:
                same = False
            if not same:
                differ.append(name)
        else:
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
    if differ:
        print("out of date or missing: %s" % ", ".join(differ), file=sys.stderr)
    return 1 if differ else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
