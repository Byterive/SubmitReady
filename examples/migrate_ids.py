"""Match the finding ids of a schema 1.0 report to those of a 1.1 report of the same files.

usage: python migrate_ids.py OLD.json NEW.json

Ids changed once, when they stopped depending on the wording of the message. This prints one
"old new" line for each finding found in both, so that a saved list of accepted findings can be
carried over. It matches on rule, path, line and message, which did not change with the ids: make
both reports from the same unchanged files, with --format json.
"""
import json
import sys


def matching(old, new):
    """(old id, new id) for each finding in both reports, in the old report's order."""
    def key(f):
        return f["rule"], f.get("path"), f.get("line"), f["detail"]

    waiting = {}
    for f in new["findings"]:
        waiting.setdefault(key(f), []).append(f["id"])
    return [(f["id"], waiting[key(f)].pop(0)) for f in old["findings"] if waiting.get(key(f))]


def main(argv):
    if len(argv) != 2:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 3
    reports = []
    for path in argv:
        with open(path, encoding="utf-8") as fh:
            reports.append(json.load(fh))
    pairs = matching(*reports)
    for old_id, new_id in pairs:
        print(old_id, new_id)
    left = len(reports[0]["findings"]) - len(pairs)
    if left:
        print("%d old finding(s) had no match" % left, file=sys.stderr)
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
