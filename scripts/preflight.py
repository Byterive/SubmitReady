#!/usr/bin/env python3
"""submitready: check a Claude plugin against the plugin directory's submission rules.

Standard library only; reads the plugin and never changes it.

    python3 scripts/preflight.py PLUGIN_FOLDER [--format md|text|json] [--out FILE] [--replace]
                                 [--verified] [--fix-to NEW_FOLDER] [--list-rules]

Exit codes: 0 nothing blocks or holds, 1 a reviewer hold, 2 something blocks,
stops validation or would be refused, 3 the folder could not be checked.
"""
import argparse
import importlib
import os
import sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the installed plugin
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import engine  # noqa: E402
import layout  # noqa: E402
import safe_write  # noqa: E402

RULE_MODULES = ("rules_layout", "rules_behaviour", "rules_restricted", "rules_config")


def load_rules():
    for name in RULE_MODULES:
        importlib.import_module(name)
    return engine.REGISTRY


def pick_plugin(path):
    """The plugin folder to check, or raise ValueError with the choices."""
    path = os.path.abspath(path)
    if os.path.isfile(os.path.join(path, layout.MANIFEST)):
        return path, None
    found = layout.find_plugins(path)
    if len(found) == 1:
        return found[0], "found the plugin in %s" % os.path.relpath(found[0], path)
    if len(found) > 1:
        names = "\n".join("  %s" % os.path.relpath(f, path) for f in found)
        raise ValueError("Pick one plugin first. This folder holds %d plugins:\n%s" % (len(found), names))
    return path, None


def main(argv=None):
    p = argparse.ArgumentParser(prog="preflight.py", description=__doc__.split("\n\n")[0])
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
        print(str(exc), file=sys.stderr)
        return 3
    if note:
        print(note, file=sys.stderr)

    import report  # noqa: E402
    options = engine.Options(verified=args.verified)
    changes = None
    try:
        result = engine.run(root, options)
        if args.fix_to:
            import fixcopy  # noqa: E402
            changes = fixcopy.write_copy(root, args.fix_to)
            before = len(result.findings)
            result = engine.run(os.path.abspath(args.fix_to), options)
            changes.append("the fixed copy has %d finding%s left (the original had %d)" % (
                len(result.findings), "" if len(result.findings) == 1 else "s", before))
    except (OSError, safe_write.RefusedWrite) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 3

    ctx_manifest = engine.Context(layout.read_layout(result.root), options).manifest
    out = report.FORMATS[args.format](result, ctx_manifest, changes)
    if args.out:
        try:
            safe_write.write_text(args.out, out, read_only=[root], replace_ok=args.replace)
        except (OSError, safe_write.RefusedWrite) as exc:
            print("error: %s" % exc, file=sys.stderr)
            return 3
        print("report written to %s" % os.path.abspath(args.out), file=sys.stderr)
    else:
        sys.stdout.write(out)
    return result.exit_code()


if __name__ == "__main__":
    sys.exit(main())
