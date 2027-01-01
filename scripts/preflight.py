#!/usr/bin/env python3
"""submitready: check a Claude plugin against the plugin directory's submission rules.

Standard library only; reads the plugin and never changes it.

    python3 scripts/preflight.py PLUGIN_FOLDER [--format md|text|json] [--out FILE] [--replace]
                                 [--verified] [--fix-to NEW_FOLDER] [--list-rules]

Exit codes, the first that applies: 3 usage error or the folder could not be
checked, 2 something blocks, stops validation or would be refused, 1 a reviewer
hold, 4 incomplete (a check could not run to the end), 0 nothing of these.
"""
import argparse
import importlib
import json
import os
import sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the installed plugin
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import engine  # noqa: E402
import layout  # noqa: E402
import safe_write  # noqa: E402
from redact import redact  # noqa: E402

RULE_MODULES = ("rules_layout", "rules_behaviour", "rules_restricted", "rules_config", "rules_inputs")


class UsageError(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        # argparse would exit 2, which means "blocked" here.
        self.print_usage(sys.stderr)
        raise UsageError(message)


def load_rules():
    for name in RULE_MODULES:
        importlib.import_module(name)
    return engine.REGISTRY


def pick_plugin(path):
    """The plugin folder to check, or raise ValueError with the choices."""
    path = os.path.abspath(path)
    if os.path.isfile(os.path.join(path, layout.MANIFEST)):
        return path, None
    failed = []
    found = layout.find_plugins(path, failed=failed)
    for folder in failed:
        print("could not look for plugins in %s" % folder, file=sys.stderr)
    if len(found) == 1:
        return found[0], "found the plugin in %s" % os.path.relpath(found[0], path)
    if len(found) > 1:
        names = "\n".join("  %s" % os.path.relpath(f, path) for f in found)
        raise ValueError("Pick one plugin first. This folder holds %d plugins:\n%s" % (len(found), names))
    return path, None


def _emit(text):
    try:
        sys.stdout.write(text)
    except UnicodeEncodeError:  # a console that cannot show a character in the plugin's name
        sys.stdout.flush()
        sys.stdout.buffer.write(text.encode("utf-8"))


def _wants_json(argv):
    return any(a == "--format=json" or (a == "--format" and argv[i + 1:i + 2] == ["json"])
               for i, a in enumerate(argv))


def _fail(message, argv):
    """Report why nothing could be checked. Returns exit code 3."""
    message = redact(message)
    print(message, file=sys.stderr)
    if _wants_json(argv):
        _emit(json.dumps({"error": message, "exit_code": 3, "verdict": "Not checked: %s" % message}, indent=2) + "\n")
    return 3


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        return _check(argv)
    except UsageError as exc:
        return _fail("usage error: %s" % exc, argv)
    except (OSError, safe_write.RefusedWrite) as exc:
        return _fail("error: %s" % exc, argv)
    except Exception as exc:  # Python would exit 1, which means "held for review" here
        return _fail("error: submitready failed (%s)" % engine.where(exc), argv)


def _check(argv):
    p = _Parser(prog="preflight.py", description=__doc__.split("\n\n")[0])
    p.add_argument("plugin", nargs="?", default=".", help="plugin folder, or a repository that holds one plugin")
    p.add_argument("--format", choices=("md", "text", "json"), default="md")
    p.add_argument("--out", help="write the report to this file instead of printing it")
    p.add_argument("--replace", action="store_true", help="let --out replace an existing report file")
    p.add_argument("--verified", action="store_true",
                   help="the publishing organization has Verified status in the developer portal")
    p.add_argument("--fix-to", metavar="NEW_FOLDER",
                   help="write a fixed copy of the plugin to this new folder, then check the copy")
    p.add_argument("--list-rules", action="store_true", help="list every rule and exit")
    args = p.parse_args(argv)

    rules = load_rules()
    if args.list_rules:
        for r in sorted(rules.values(), key=lambda r: r.id):
            print("%s  %-16s %s  (%s, read %s)" % (r.id, engine.LABELS[r.severity], r.title, r.source, r.checked))
        return 0

    try:
        root, note = pick_plugin(args.plugin)
    except ValueError as exc:
        return _fail(str(exc), argv)
    if note:
        print(note, file=sys.stderr)

    import report  # noqa: E402
    options = engine.Options(verified=args.verified)
    changes = None
    result = engine.run(root, options)
    if args.fix_to:
        import fixcopy  # noqa: E402
        skipped = []
        changes = fixcopy.write_copy(root, args.fix_to, skipped)
        before = len(result.findings)
        result = engine.run(os.path.abspath(args.fix_to), options)
        # A file left out because it could not be read must not make the copy look checked.
        result.problems += [{"path": redact(s), "state": "unreadable", "reason": "left out of the fixed copy"}
                            for s in skipped]
        changes.append("the fixed copy has %d finding%s left (the original had %d)" % (
            len(result.findings), "" if len(result.findings) == 1 else "s", before))
        changes = [redact(c) for c in changes]

    ctx_manifest = engine.Context(layout.read_layout(result.root), options).manifest
    out = report.FORMATS[args.format](result, ctx_manifest, changes)
    if args.out:
        safe_write.write_text(args.out, out, read_only=[root], replace_ok=args.replace)
        print("report written to %s" % os.path.abspath(args.out), file=sys.stderr)
    else:
        _emit(out)
    return result.exit_code()


if __name__ == "__main__":
    sys.exit(main())
