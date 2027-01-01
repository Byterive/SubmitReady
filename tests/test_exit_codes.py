"""Exit codes and their precedence (D4): 3 over 2 over 1 over 4 over 0."""
import itertools
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

from tests import helpers
from tests.test_report_and_cli import run_cli
from tests.test_reliability import unreadable
from submitready.core import engine
from submitready.core import report

PREFLIGHT = os.path.join(helpers.SCRIPTS, "preflight.py")


def rule_giving(rule_id, severity):
    return engine.Rule(rule_id, "t", severity, "s", "f", lambda ctx: ["x"])


def broken_rule():
    def check(ctx):
        raise RuntimeError("no")
    return engine.Rule("E1", "t", "block", "s", "f", check)


class PrecedenceTest(helpers.PluginTest):
    def test_every_combination(self):
        root = self.plugin()
        parts = ("block", "hold", "warning", "incomplete")
        for size in range(len(parts) + 1):
            for chosen in itertools.combinations(parts, size):
                with self.subTest(chosen=chosen):
                    rules = [rule_giving("R" + p, p) for p in chosen if p != "incomplete"]
                    if "incomplete" in chosen:
                        rules.append(broken_rule())
                    res = engine.run(root, rules=rules)
                    want = 2 if "block" in chosen else 1 if "hold" in chosen else 4 if "incomplete" in chosen else 0
                    self.assertEqual(res.exit_code(), want)
                    self.assertEqual(bool(res.incomplete()), "incomplete" in chosen)

    def test_stops_and_refused_are_2(self):
        root = self.plugin()
        for severity in ("stops", "refused"):
            res = engine.run(root, rules=[rule_giving("R1", severity), broken_rule()])
            self.assertEqual(res.exit_code(), 2)


class CliExitTest(helpers.PluginTest):
    def test_each_code_from_the_command_line(self):
        self.assertEqual(run_cli(self.plugin())[0], 0)
        held = helpers.write_plugin(os.path.join(self.tmp, "h"), manifest=helpers.good_manifest(name="test-plugin"))
        self.assertEqual(run_cli(held)[0], 1)
        blocked = helpers.write_plugin(os.path.join(self.tmp, "b"), readme=None)
        self.assertEqual(run_cli(blocked)[0], 2)
        self.assertEqual(run_cli(os.path.join(self.tmp, "nowhere"))[0], 3)
        with unreadable("SKILL.md"):
            code, out, _ = run_cli(self.tmp + "/plugin", "--format", "json")
        self.assertEqual(code, 4)
        data = json.loads(out)
        self.assertEqual(data["exit_code"], 4)
        self.assertTrue([c for c in data["checks"] if c["status"] == "not_checked"])
        self.assertNotIn("Ready to validate", data["verdict"])

    def test_incomplete_checks_are_shown_beside_a_block(self):
        root = self.plugin(readme=None)
        for fmt in ("md", "text", "json"):
            with unreadable("SKILL.md"):
                code, out, _ = run_cli(root, "--format", fmt)
            self.assertEqual(code, 2)
            self.assertIn("B13", out, fmt)
            self.assertIn("could not read", out, fmt)

    def test_a_file_left_out_of_the_fixed_copy_keeps_the_run_incomplete(self):
        root = self.plugin(files={"docs/secretive.md": "words\n"})
        dest = os.path.join(self.tmp, "fixed")
        with unreadable("secretive.md"):
            code, out, _ = run_cli(root, "--fix-to", dest, "--format", "json")
        self.assertEqual(code, 4)
        data = json.loads(out)
        self.assertIn(("docs/secretive.md", "unreadable"), [(p["path"], p["state"]) for p in data["problems"]])
        self.assertFalse(os.path.exists(os.path.join(dest, "docs", "secretive.md")))

    def test_usage_errors_are_3(self):
        for args in (["--nonsense"], ["--format", "xml"], ["a", "b"], ["--out"]):
            with self.subTest(args=args):
                code, _, err = run_cli(*args)
                self.assertEqual(code, 3)
                self.assertTrue(err)

    def test_errors_stay_parseable_as_json(self):
        marketplace = os.path.join(self.tmp, "m")
        helpers.write_plugin(os.path.join(marketplace, "a"))
        helpers.write_plugin(os.path.join(marketplace, "b"))
        for args in (["--format", "json", "--nonsense"], [os.path.join(self.tmp, "no"), "--format=json"],
                     [marketplace, "--format", "json"]):
            with self.subTest(args=args):
                code, out, _ = run_cli(*args)
                self.assertEqual(code, 3)
                data = json.loads(out)
                self.assertEqual(data["exit_code"], 3)
                self.assertTrue(data["error"])

    def test_a_failure_inside_the_checker_is_3_not_1(self):
        def boom(*args):
            raise RuntimeError("private detail")
        with mock.patch.dict(report.FORMATS, {"md": boom}):
            code, _, err = run_cli(self.plugin())
        self.assertEqual(code, 3)
        self.assertNotIn("private detail", err)
        self.assertNotIn("Traceback", err)

    def test_help_is_still_0(self):
        p = subprocess.run([sys.executable, "-I", PREFLIGHT, "--help"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)

    def test_a_name_the_console_cannot_encode(self):
        root = self.plugin(manifest=helpers.good_manifest(displayName="\u65e5\u8a18"))
        env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
        p = subprocess.run([sys.executable, PREFLIGHT, root, "--format", "json"], capture_output=True, env=env)
        self.assertNotIn(b"Traceback", p.stderr)
        self.assertEqual(json.loads(p.stdout.decode("utf-8"))["exit_code"], p.returncode)


if __name__ == "__main__":
    unittest.main()
