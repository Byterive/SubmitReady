"""Where a report may be written, ignored plugin folders, odd types and bytes, and paths in reports."""
import json
import os
import subprocess
import sys
import unittest

from submitready import api
from tests import helpers
from tests.test_api_and_command import command
from tests.test_contract import SCHEMA, problems

WINDOWS = os.name == "nt"
TOKEN_NAME = "ghp_" + "a1b2" * 9


def follows_schema(test, data):
    with open(SCHEMA, encoding="utf-8") as fh:
        schema = json.load(fh)
    test.assertEqual(problems(data, schema, schema), [])


class OutputProtectionTest(helpers.PluginTest):
    def setUp(self):
        super().setUp()
        self.root = helpers.write_plugin(os.path.join(self.tmp, "p"), files={".DS_Store": "x"})
        self.fixed = os.path.join(self.tmp, "fixed")
        self.before = helpers.snapshot(self.root)

    def refused(self, out, *more, fix=True):
        args = ["check", self.root, "--out", out, "--replace"] + list(more)
        code, _, err = command(*(args + (["--fix-to", self.fixed] if fix else [])))
        self.assertEqual(code, 3, err)
        self.assertEqual(helpers.snapshot(self.root), self.before)
        return err

    def test_inside_the_original(self):
        for fix in (False, True):
            for out in (os.path.join(self.root, "r.md"), os.path.join(self.root, ".claude-plugin", "plugin.json"),
                        os.path.join(self.root, "..", "plugin", "r.md")):
                with self.subTest(out=out, fix=fix):
                    self.refused(out, fix=fix)

    def test_inside_the_copy_is_refused_before_the_copy_is_made(self):
        for out in (os.path.join(self.fixed, "r.md"), os.path.join(self.fixed, ".claude-plugin", "plugin.json"),
                    os.path.join(self.fixed, "skills", "r.md"), self.fixed):
            with self.subTest(out=out):
                self.refused(out)
                self.assertFalse(os.path.exists(self.fixed), "a refused run left a copy behind")

    def test_the_old_script_refuses_too(self):
        p = subprocess.run([sys.executable, os.path.join(helpers.SCRIPTS, "preflight.py"), self.root, "--fix-to",
                            self.fixed, "--out", os.path.join(self.fixed, ".claude-plugin", "plugin.json"),
                            "--replace"], capture_output=True, timeout=60)
        self.assertEqual(p.returncode, 3, p.stderr)
        self.assertFalse(os.path.exists(self.fixed))

    def test_the_report_object_protects_both(self):
        report = api.check(self.root, fix_to=self.fixed)
        manifest = os.path.join(self.fixed, ".claude-plugin", "plugin.json")
        with open(manifest, "rb") as fh:
            before = fh.read()
        for out in (manifest, os.path.join(self.root, "r.json")):
            self.assertRaises(api.InputError, report.write, out, "json", replace=True)
        with open(manifest, "rb") as fh:
            self.assertEqual(fh.read(), before)

    def link(self, link, target, folder):
        if WINDOWS and folder:
            subprocess.run(["cmd", "/c", "mklink", "/J", link, target], check=True, capture_output=True)
            self.addCleanup(lambda: os.path.lexists(link) and os.rmdir(link))
        else:
            try:
                os.symlink(target, link, target_is_directory=folder)
            except OSError:
                self.skipTest("this system does not let the test make a symbolic link")

    def test_through_a_linked_folder(self):
        os.mkdir(os.path.join(self.tmp, "work"))
        into_original = os.path.join(self.tmp, "work", "a")
        self.link(into_original, self.root, True)
        self.refused(os.path.join(into_original, "r.md"))
        self.assertFalse(os.path.exists(self.fixed))
        # The copy reached through a link to its parent: --fix-to by one path, --out by the other.
        alias = os.path.join(self.tmp, "work", "b")
        self.link(alias, self.tmp, True)
        self.refused(os.path.join(alias, "fixed", "r.md"))
        self.assertFalse(os.path.exists(self.fixed))

    def test_through_a_linked_file(self):
        link = os.path.join(self.tmp, "report.md")
        self.link(link, os.path.join(self.root, "README.md"), False)
        self.refused(link)

    def test_outside_both_and_nothing_else_changes(self):
        plain = os.path.join(self.tmp, "plain")
        api.check(self.root, fix_to=plain)
        out = os.path.join(self.tmp, "report.json")
        code = command("check", self.root, "--fix-to", self.fixed, "--out", out, "--format", "json")[0]
        self.assertEqual(code, 0)
        with open(out, encoding="utf-8") as fh:
            follows_schema(self, json.load(fh))
        self.assertEqual(helpers.snapshot(self.root), self.before)
        self.assertEqual(helpers.snapshot(self.fixed), helpers.snapshot(plain))
        self.assertEqual(command("check", self.root, "--out", out)[0], 3)  # exists, no --replace
        self.assertEqual(command("check", self.root, "--out", out, "--replace")[0], 2)


@unittest.skipUnless(helpers.has_git(), "needs git")
class IgnoredFolderTest(helpers.PluginTest):
    def repo(self, ignore, **kwargs):
        top = os.path.join(self.tmp, "repo")
        root = helpers.write_plugin(os.path.join(top, "local"), **kwargs)
        helpers.put(top, ".gitignore", ignore)
        helpers.git_init(top)
        return root

    def test_the_files_are_checked_and_it_is_not_a_pass(self):
        for ignore in ("local/\n", "local/plugin/*\n"):
            with self.subTest(ignore=ignore):
                self.tmp = os.path.join(self.tmp, str(len(ignore)))
                root = self.repo(ignore)
                report = api.check(root)
                self.assertEqual([f["rule"] for f in report.findings if f["severity"] == "block"], [])
                self.assertGreater(report.data["files"], 3)
                self.assertEqual((report.exit_code, report.technical_verdict), (4, "incomplete"))
                for fmt in ("md", "text", "json"):
                    self.assertIn("Git ignores", report.render(fmt))
                follows_schema(self, report.data)

    def test_blocking_findings_still_block(self):
        root = self.repo("local/\n", files={".DS_Store": "x"})
        report = api.check(root)
        self.assertEqual(report.exit_code, 2)
        self.assertIn("Git ignores", report.verdict)
        self.assertIn("L04", [f["rule"] for f in report.findings])

    def test_a_partly_ignored_plugin_is_as_before(self):
        root = self.repo("*.log\n", files={"debug.log": "x"})
        report = api.check(root)
        self.assertEqual(report.exit_code, 0)
        self.assertNotIn("Git ignores", report.verdict)

    def test_a_fixed_copy_in_an_ignored_place_is_checked_in_full(self):
        top = os.path.join(self.tmp, "repo")
        os.makedirs(top)
        helpers.put(top, ".gitignore", "dist/\n*.log\n")
        os.makedirs(os.path.join(top, "dist"))
        helpers.git_init(top)
        root = helpers.write_plugin(os.path.join(self.tmp, "src"), files={"a.log": "x"})
        for name in ("dist", "."):
            with self.subTest(under=name):
                dest = os.path.join(top, name, "fixed")
                report = api.check(root, fix_to=dest)
                self.assertEqual(report.exit_code, 0, report.render("text"))
                written = sum(len(files) for _, _, files in os.walk(dest))
                self.assertEqual(report.data["files"], written)  # nothing is left out of the check
                self.assertTrue(os.path.isfile(os.path.join(dest, "a.log")))


class ServerCommandTypeTest(helpers.PluginTest):
    def result(self, command_value):
        self.made = getattr(self, "made", 0) + 1
        server = json.dumps({"mcpServers": {"s": {"command": command_value}}})
        return self.run_rules(helpers.write_plugin(os.path.join(self.tmp, str(self.made)), files={".mcp.json": server}))

    def test_a_command_that_is_not_text_is_reported_and_b02_still_blocks(self):
        for value in (5, ["node"], {"a": 1}, None, True):
            with self.subTest(value=value):
                res = self.result(value)
                self.assertEqual([f.severity for f in res.findings if f.rule.id == "L32"], ["hold"])
                self.assertEqual([f.severity for f in res.findings if f.rule.id == "B02"], ["block"])
                self.assertEqual([c["rule"] for c in res.checks if c["status"] == "error"], [])
                self.assertEqual(res.exit_code(), 2)

    def test_a_text_command_is_as_before(self):
        res = self.result("node")
        self.assertEqual([f.rule.id for f in res.findings if f.rule.id in ("L32", "B02")], ["B02"])


class MaskedPathTest(helpers.PluginTest):
    def test_a_credential_in_a_folder_name_is_masked_everywhere_it_is_shown(self):
        root = helpers.write_plugin(os.path.join(self.tmp, TOKEN_NAME))
        fixed = os.path.join(self.tmp, TOKEN_NAME, "fixed")
        out = os.path.join(self.tmp, TOKEN_NAME, "report.json")
        for args in (["--format", "md"], ["--format", "text"], ["--format", "json"],
                     ["--format", "json", "--out", out]):
            with self.subTest(args=args):
                code, printed, err = command("check", root, *args)
                self.assertEqual(code, 0, err)
                self.assertNotIn(TOKEN_NAME, printed + err)
        with open(out, encoding="utf-8") as fh:
            self.assertNotIn(TOKEN_NAME, fh.read())
        report = api.check(root, fix_to=fixed)
        for fmt in ("md", "text", "json"):
            self.assertNotIn(TOKEN_NAME, report.render(fmt))
        self.assertEqual(report.source, os.path.abspath(root))  # the caller still gets the real path
        self.assertIn("masked", report.data["revalidate"]["note"])
        follows_schema(self, report.data)
        code, printed, err = command("check", os.path.join(self.tmp, TOKEN_NAME, "none"), "--format", "json")
        self.assertEqual(code, 3)
        self.assertNotIn(TOKEN_NAME, printed + err)


class UnicodeFixTest(helpers.PluginTest):
    def test_half_a_surrogate_pair_in_a_manifest_that_is_rewritten(self):
        manifest = '{"name": "a-b", "version": "1.0.0", "description": "x\\ud800", "license": "MIT", ' \
                   '"hooks": "./hooks/hooks.json"}'
        root = self.plugin(manifest=manifest, files={"hooks/hooks.json": '{"hooks": {}}'})
        dest = os.path.join(self.tmp, "fixed")
        report = api.check(root, fix_to=dest)
        with open(os.path.join(dest, ".claude-plugin", "plugin.json"), "rb") as fh:
            written = json.loads(fh.read().decode("utf-8"))
        self.assertEqual(written["description"], "x\ud800")
        self.assertNotIn("hooks", written)
        self.assertEqual(report.exit_code, report.data["exit_code"])

    def test_bytes_that_are_not_utf_8_survive_the_rewrites(self):
        script = b"#!/bin/sh\n# caf\xe9 \xff\n" + helpers.PLUGIN_ROOT.encode() + b"/bin/tool.sh\n"
        attributes = b"# caf\xe9\n*.md export-ignore\n*.txt text\n"
        root = self.plugin(files={"bin/tool.sh": script, ".gitattributes": attributes})
        dest = os.path.join(self.tmp, "fixed")
        api.check(root, fix_to=dest)
        with open(os.path.join(dest, "scripts", "tool.sh"), "rb") as fh:
            self.assertEqual(fh.read(), script.replace(b"/bin/tool.sh", b"/scripts/tool.sh"))
        with open(os.path.join(dest, ".gitattributes"), "rb") as fh:
            self.assertEqual(fh.read(), b"# caf\xe9\n*.txt text\n")

    @unittest.skipUnless(sys.platform.startswith("linux") and helpers.has_git(), "needs names that are not UTF-8")
    def test_a_file_name_that_is_not_utf_8_is_not_dropped(self):
        root = self.plugin()
        with open(os.path.join(os.fsencode(root), b"caf\xe9.bin"), "wb") as fh:
            fh.write(b"\0\1")
        helpers.git_init(root)
        report = api.check(root)
        self.assertIn("L14", [f["rule"] for f in report.findings])
        report = api.check(root, fix_to=os.path.join(self.tmp, "fixed"))
        self.assertIn(b"caf\xe9.bin", os.listdir(os.fsencode(os.path.join(self.tmp, "fixed"))))
        report.render("md")


if __name__ == "__main__":
    unittest.main()
