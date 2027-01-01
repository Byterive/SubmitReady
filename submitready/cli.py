"""The command line: "submitready", and the older scripts/preflight.py options.

Nothing is asked: every choice is an option. Exit codes, the first that applies: 3 usage
error or the folder could not be checked, 2 something blocks, stops validation or would be
refused, 1 a reviewer hold, 4 incomplete (a check could not run to the end), 0 nothing of these.
"""
import argparse
import json
import os
import sys

from . import api
from .core import contract, engine, safe_write
from .core.redact import redact
from .rules import load as load_rules

LEGACY_HELP = "submitready: check a Claude plugin against the plugin directory's submission rules."


class UsageError(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        # argparse would exit 2, which means "blocked" here.
        self.print_usage(sys.stderr)
        raise UsageError(message)


def _check_options(p):
    p.add_argument("plugin", nargs="?", default=".", help="plugin folder, or a repository that holds one plugin")
    p.add_argument("--target", default="claude", help="the platform; claude is the only one so far")
    p.add_argument("--format", choices=("md", "text", "json"), default="md")
    p.add_argument("--out", help="write the report to this file instead of printing it")
    p.add_argument("--replace", action="store_true", help="let --out replace an existing report file")
    p.add_argument("--verified", action="store_true",
                   help="the publishing organization has Verified status in the developer portal")
    p.add_argument("--fix-to", metavar="NEW_FOLDER",
                   help="write a fixed copy of the plugin to this new folder, then check the copy")
    p.add_argument("--strict-freshness", action="store_true",
                   help="exit 4 instead of 0 when a rule's source is past its review date")
    p.add_argument("--as-of", metavar="YYYY-MM-DD", help="judge freshness on this day instead of today")
    p.add_argument("--review-days", metavar="KIND=DAYS", action="append", default=[],
                   help="change a review interval: policy (30), technical (90) or format (180)")


def _emit(text, utf8=False):
    """Print. With utf8, for JSON, the bytes are UTF-8 whatever the console or pipe would choose."""
    buffer = getattr(sys.stdout, "buffer", None)
    if utf8 and buffer is not None:
        sys.stdout.flush()
        buffer.write(text.encode("utf-8", "replace"))
        buffer.flush()
        return
    try:
        sys.stdout.write(text)
    except UnicodeEncodeError:  # a console that cannot show a character in the plugin's name
        sys.stdout.flush()
        sys.stdout.buffer.write(text.encode("utf-8"))


def _dump(data):
    _emit(json.dumps(data, indent=2, ensure_ascii=False) + "\n", utf8=True)


def _option(argv, name, default=None):
    """The value of --name in argv, read without the parser: it is needed when parsing failed."""
    for i, a in enumerate(argv):
        if a == name and argv[i + 1:i + 2]:
            return argv[i + 1]
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


def _fail(message, argv):
    """Report why nothing could be checked. Returns exit code 3."""
    message = redact(message)
    print(message, file=sys.stderr)
    if _option(argv, "--format") == "json":
        _dump(contract.error(message, redact(_option(argv, "--target", "claude"))))
    return 3


def _guarded(run, argv):
    try:
        return run(argv)
    except UsageError as exc:
        return _fail("usage error: %s" % exc, argv)
    except api.InputError as exc:
        return _fail(str(exc), argv)
    except (OSError, safe_write.RefusedWrite) as exc:
        return _fail("error: %s" % exc, argv)
    except Exception as exc:  # Python would exit 1, which means "held for review" here
        return _fail("error: submitready failed (%s)" % engine.where(exc), argv)


def _review_days(values):
    days = {}
    for value in values:
        kind, _, number = value.partition("=")
        if not number.isdigit():
            raise UsageError("--review-days takes KIND=DAYS, such as policy=30")
        days[kind] = int(number)
    return days


def _run_check(args, eligibility):
    report = api.check(args.plugin, args.target, args.verified, args.fix_to, args.out, args.replace,
                       as_of=args.as_of, review_days=_review_days(args.review_days),
                       strict_freshness=args.strict_freshness)
    for note in report.notes:
        print(note, file=sys.stderr)
    if args.out:
        report.write(args.out, args.format, args.replace, eligibility)
        print("report written to %s" % redact(os.path.abspath(args.out)), file=sys.stderr)
    else:
        _emit(report.render(args.format, eligibility=eligibility), utf8=args.format == "json")
    return report.exit_code


def _print_rules(rules):
    for r in rules:
        print("%s  %-16s %s  (%s, read %s)" % (r["id"], engine.LABELS[r["severity"]], r["title"], r["source"],
                                               r["last_verified"]))


def _legacy(argv):
    p = _Parser(prog="preflight.py", description=LEGACY_HELP)
    _check_options(p)
    p.add_argument("--list-rules", action="store_true", help="list every rule and exit")
    args = p.parse_args(argv)
    if args.list_rules:
        _print_rules(api.list_rules())
        return 0
    return _run_check(args, eligibility=False)


def _command(argv):
    p = _Parser(prog="submitready", description="Check a plugin folder before you submit it.")
    p.add_argument("--version", action="store_true", help="show the versions and exit")
    commands = p.add_subparsers(dest="command", metavar="COMMAND")
    _check_options(commands.add_parser("check", help="check a plugin folder"))
    rules = commands.add_parser("rules", help="the rules").add_subparsers(dest="action", metavar="ACTION",
                                                                          required=True)
    for name, sub in (("list", rules.add_parser("list", help="list every rule")),
                      ("version", commands.add_parser("version", help="show the versions"))):
        sub.add_argument("--format", choices=("text", "json"), default="text")
    args = p.parse_args(argv)

    if args.version or args.command == "version":
        info = api.versions()
        if getattr(args, "format", "text") == "json":
            _dump(info)
        else:
            print("submitready %s (rules %s, JSON schema %s, targets: %s)" % (
                info["tool_version"], info["ruleset_version"], info["schema_version"], ", ".join(info["targets"])))
        return 0
    if args.command == "rules":
        if args.format == "json":
            _dump(dict(contract.envelope(), rules=api.list_rules()))
        else:
            _print_rules(api.list_rules())
        return 0
    if args.command == "check":
        return _run_check(args, eligibility=True)
    p.error("give a command: check, rules list or version")


def legacy_main(argv=None):
    """The options scripts/preflight.py has always had."""
    return _guarded(_legacy, list(sys.argv[1:] if argv is None else argv))


def main(argv=None):
    """The "submitready" command."""
    return _guarded(_command, list(sys.argv[1:] if argv is None else argv))
