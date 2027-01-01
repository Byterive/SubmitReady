"""The Python API, the "submitready" command, and running it from other folders."""
import io
import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

import submitready
from submitready import api, cli
from tests import helpers
from tests.test_contract import SCHEMA, problems

WRAPPER = os.path.join(helpers.SCRIPTS, "preflight.py")


def command(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = cli.main(list(args))
    return code, out.getvalue(), err.getvalue()


def follows_schema(test, data):
    with open(SCHEMA, encoding="utf-8") as fh:
        schema = json.load(fh)
    test.assertEqual(problems(data, schema, schema), [])


class ApiTest(helpers.PluginTest):
    def test_the_api_and_the_command_give_the_same_report(self):
        root = self.plugin(licence=False, manifest=helpers.good_manifest(license=None), files={".DS_Store": "x"})
        code, out, _ = command("check", root, "--format", "json")
        report = submitready.check(root)
        self.assertEqual(json.loads(out), report.data)
        self.assertEqual((code, report.technical_verdict), (2, "blocked"))
        follows_schema(self, report.data)

    def test_nothing_is_printed_and_no_flag_is_changed(self):
        root = os.path.join(self.tmp, "repo")
        helpers.write_plugin(os.path.join(root, "one"))
        before = sys.dont_write_bytecode
        sys.dont_write_bytecode = False
        try:
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                report = api.check(root)
            self.assertFalse(sys.dont_write_bytecode)
        finally:
            sys.dont_write_bytecode = before
        self.assertEqual((out.getvalue(), err.getvalue()), ("", ""))
        self.assertTrue(report.notes[0].startswith("found the plugin in "))

    def test_paths_can_be_path_objects(self):
        import pathlib
        self.assertEqual(api.check(pathlib.Path(self.plugin())).exit_code, 0)

    def test_errors_are_input_errors_without_secrets(self):
        secret = "ghp_" + "a" * 36
        for root in (os.path.join(self.tmp, "no", secret), ):
            with self.subTest(root=root):
                try:
                    report = api.check(root, fix_to=os.path.join(self.tmp, "fixed"))
                except api.InputError as exc:
                    self.assertNotIn(secret, str(exc))
                    self.assertIsNone(exc.__cause__)
                else:
                    self.assertNotEqual(report.exit_code, 0)
                    self.assertNotIn(secret, report.render("md"))

    def test_only_claude_is_a_target(self):
        root = self.plugin()
        for target in ("openai", "antigravity", "gemini-cli", "all"):
            with self.subTest(target=target):
                self.assertRaises(api.UnsupportedTarget, api.check, root, target)
                code, out, err = command("check", root, "--target", target, "--format", "json")
                data = json.loads(out)
                self.assertEqual((code, data["technical_verdict"], data["target"]), (3, "not_run", target))
                self.assertIn("supported: claude", err)
                follows_schema(self, data)
        self.assertEqual(command("check", root, "--target", "claude")[0], 0)

    def test_fix_to_reports_both_verdicts(self):
        root = self.plugin(files={".DS_Store": "x"})
        report = api.check(root, fix_to=os.path.join(self.tmp, "fixed"))
        data = report.data
        self.assertEqual((data["original"]["technical_verdict"], data["original"]["exit_code"]), ("blocked", 2))
        self.assertEqual((data["technical_verdict"], data["exit_code"]), ("passed", 0))
        self.assertEqual(data["plugin"], os.path.abspath(os.path.join(self.tmp, "fixed")))
        follows_schema(self, data)
        for fmt, original, copy in (("md", "**Original folder:** Not ready", "**Fixed copy:** Ready"),
                                    ("text", "original folder: Not ready", "fixed copy: Ready")):
            text = report.render(fmt)
            self.assertIn(original, text)
            self.assertIn(copy, text)


class HostileValueTest(helpers.PluginTest):
    def test_a_credential_in_the_name_or_a_folder_is_masked_everywhere(self):
        secret = "ghp_" + "a1b2" * 9
        root = os.path.join(self.tmp, "repo")
        helpers.write_plugin(os.path.join(root, secret),
                             manifest=helpers.good_manifest(name=secret, displayName=secret, version=secret))
        folder = os.path.abspath(os.path.join(root, secret, "plugin"))
        # The folder's own path is printed as the caller gave it; nothing read from inside it may be.
        for fmt in ("md", "text"):
            self.assertNotIn(secret, command("check", folder, "--format", fmt)[1].replace(folder, ""))
        data = api.check(folder).data
        self.assertNotIn(secret, json.dumps(data["package"]["name"]) + json.dumps(data["package"]["version"])
                         + json.dumps(data["findings"]))
        self.assertNotIn(secret, " ".join(api.check(root).notes))

    def test_a_lone_surrogate_in_a_name_does_not_stop_the_run(self):
        root = self.plugin(manifest='{"name": "a\\ud800b", "version": "1.0.0", "description": "x", "license": "MIT", "homepage": "http://a\\ud800"}')
        report = api.check(root)
        self.assertEqual(report.exit_code, 2)
        self.assertTrue(all(f["id"] for f in report.findings))
        p = subprocess.run([sys.executable, WRAPPER, root, "--format", "json"], capture_output=True, timeout=60)
        self.assertEqual(p.returncode, 2, p.stderr)
        json.loads(p.stdout.decode("utf-8"))
        for number, fmt in enumerate(("md", "text", "json")):
            with self.subTest(fmt=fmt):
                out = os.path.join(self.tmp, "report%d" % number)
                for more in ([], ["--out", out]):
                    p = subprocess.run([sys.executable, WRAPPER, root, "--format", fmt] + more, capture_output=True,
                                       timeout=60)
                    self.assertEqual(p.returncode, 2, p.stderr)
                with open(out, encoding="utf-8") as fh:
                    self.assertIn("http://a?", fh.read())


class CommandTest(helpers.PluginTest):
    def test_eligibility_is_shown_by_check_and_not_by_the_old_script(self):
        root = self.plugin()
        self.assertIn("Publishing eligibility: unknown", command("check", root)[1])
        self.assertIn("Publishing eligibility: unknown", command("check", root, "--format", "text")[1])
        self.assertNotIn("eligibility", api.check(root).render("md"))

    def test_rules_and_version(self):
        code, out, _ = command("rules", "list", "--format", "json")
        data = json.loads(out)
        self.assertEqual((code, len(data["rules"])), (0, len(api.list_rules())))
        self.assertIn("ruleset_version", data)
        self.assertIn("L01  ", command("rules", "list")[1])
        code, out, _ = command("version")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("submitready %s " % submitready.__version__))
        self.assertEqual(json.loads(command("version", "--format", "json")[1])["targets"], ["claude"])

    def test_usage_errors_are_3(self):
        for args in ((), ("check", "--nope"), ("rules",), ("frobnicate",), ("check", "a", "b")):
            with self.subTest(args=args):
                self.assertEqual(command(*args)[0], 3)

    def test_out_is_not_written_into_the_plugin(self):
        root = self.plugin()
        before = helpers.snapshot(root)
        self.assertEqual(command("check", root, "--out", os.path.join(root, "report.md"))[0], 3)
        self.assertEqual(helpers.snapshot(root), before)


class OtherFolderTest(helpers.PluginTest):
    """Run as separate programs, from a folder that holds modules named like the ones SubmitReady uses."""

    def planted(self, *also):
        here = os.path.join(self.tmp, "cwd")
        self.marker = os.path.join(self.tmp, "ran")
        payload = "open(%r, 'w').close()\nraise SystemExit(99)\n" % self.marker
        for name in ("argparse.py", "json.py", "layout.py", "engine.py") + also:
            helpers.put(here, name, payload)
        return here

    def run_it(self, args, cwd, **env):
        full = dict(os.environ, **env)
        full.pop("PYTHONIOENCODING", None)
        full.pop("PYTHONUTF8", None)
        return subprocess.run([sys.executable] + args, cwd=cwd, env=full, capture_output=True,
                              stdin=subprocess.DEVNULL, timeout=120)

    def check_from(self, here, args, **env):
        p = self.run_it(args + [self.made, "--format", "json"], here, **env)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout.decode("utf-8"))["exit_code"], 0)
        self.assertFalse(os.path.exists(self.marker))

    def test_the_wrapper_ignores_the_current_folder(self):
        self.made = self.plugin()
        self.check_from(self.planted("importlib.py", "runpy.py", "re.py"), [WRAPPER])

    def test_the_module_form_drops_the_current_folder(self):
        # Only what is imported after the package starts. Python itself reads importlib and runpy
        # from the current folder before that: docs/multiplatform/phase-02/CLI-REFERENCE.md.
        self.made = self.plugin()
        self.check_from(self.planted(), ["-m", "submitready", "check"], PYTHONPATH=helpers.ROOT)

    def test_the_wrapper_uses_its_own_package(self):
        other = os.path.join(self.tmp, "site")
        helpers.put(other, "submitready/__init__.py", "raise SystemExit(99)\n")
        p = self.run_it([WRAPPER, self.plugin()], self.tmp, PYTHONPATH=other)
        self.assertEqual(p.returncode, 0, p.stderr)

    def test_piped_json_is_utf_8(self):
        name = "R\u00e9sum\u00e9 \u4f60\u597d"
        root = self.plugin(manifest=helpers.good_manifest(displayName=name, description="caf\u00e9"),
                           files={"docs/\u00fcber.bin": "\0"})
        for args in ([WRAPPER, root, "--format", "json"], [WRAPPER, root, "--format=json"]):
            p = self.run_it(args, self.tmp)
            data = json.loads(p.stdout.decode("utf-8"))
            self.assertIn("docs/\u00fcber.bin", [f["path"] for f in data["findings"]])

    def test_the_single_file_build_runs_and_keeps_exit_codes(self):
        pyz = os.path.join(self.tmp, "out", "submitready.pyz")
        build = os.path.join(helpers.SCRIPTS, "build_pyz.py")
        self.assertEqual(self.run_it([build, pyz], self.tmp).returncode, 0)
        self.assertNotEqual(self.run_it([build, pyz], self.tmp).returncode, 0, "it must not overwrite")
        here = self.planted()
        good = self.run_it([pyz, "check", self.plugin(), "--format", "json"], here)
        self.assertEqual((good.returncode, json.loads(good.stdout)["technical_verdict"]), (0, "passed"), good.stderr)
        bad = helpers.write_plugin(os.path.join(self.tmp, "bad"), files={".DS_Store": "x"})
        self.assertEqual(self.run_it([pyz, "check", bad], here).returncode, 2)
        self.assertFalse(os.path.exists(self.marker))
        # The schema is read from inside the file.
        code = "import sys; sys.path.insert(0, sys.argv[1]); import submitready; print(submitready.report_schema()['title'])"
        p = self.run_it(["-c", code, pyz], self.tmp)
        self.assertIn(b"SubmitReady report", p.stdout, p.stderr)


if __name__ == "__main__":
    unittest.main()
