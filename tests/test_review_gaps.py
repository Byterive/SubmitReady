"""Gaps found on review: the fixed copy, the verdict wording, masked command flags and L11."""
import json
import os
import unittest
from unittest import mock

from tests import helpers
from tests.test_report_and_cli import run_cli
from tests.test_reliability import status
from submitready.core import layout
from submitready.core import report

# Put together at run time so the file holds no command that looks real.
PLAIN = "Zx9-" + "plainvalue-77"


def unlistable(name):
    real = os.scandir

    def fake(path=".", *args):
        if os.path.basename(str(path)) == name:
            raise PermissionError(13, "Permission denied", str(path))
        return real(path, *args)
    return mock.patch("os.scandir", fake)


class FixedCopyStaysIncompleteTest(helpers.PluginTest):
    def fix(self, root):
        code, out, _ = run_cli(root, "--fix-to", os.path.join(self.tmp, "fixed"), "--format", "json")
        return code, json.loads(out)

    def test_a_folder_that_could_not_be_listed(self):
        root = self.plugin(files={"locked/a.md": "x\n"})
        with unlistable("locked"), mock.patch.object(layout, "git_top", lambda root: None):
            code, data = self.fix(root)
        self.assertEqual(code, 4)
        self.assertTrue([c for c in data["fixed_copy"] if "locked" in c])
        self.assertIn(("locked", "unreadable"), [(p["path"], p["state"]) for p in data["problems"]])
        self.assertTrue([c for c in data["checks"] if c["status"] == "not_checked"])
        self.assertIn("Not verified", data["verdict"])

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_an_original_whose_git_could_not_be_used(self):
        root = self.plugin()
        helpers.git_init(root)
        with mock.patch.object(layout, "find_git", lambda avoid: None):
            code, data = self.fix(root)
        self.assertEqual(code, 4)
        self.assertEqual([c["status"] for c in data["checks"] if c["rule"] == "L09"], ["not_checked"])


class VerdictTest(helpers.PluginTest):
    def test_holds_with_unrun_checks_are_not_called_submittable(self):
        root = self.plugin(manifest=helpers.good_manifest(hooks="./c.json"), files={"c.json": "{"})
        res = self.run_rules(root)
        verdict = report.verdict(res)
        self.assertEqual(res.exit_code(), 1)
        self.assertTrue(verdict.startswith("Not verified"), verdict)
        self.assertNotIn("Can be submitted", verdict)
        self.assertIn("1 hold", verdict)

    def test_our_own_holds_do_not_promise_a_reviewer(self):
        verdict = report.verdict(self.run_rules(self.plugin(files={".env": "a=1\n"})))
        self.assertIn("SubmitReady holds 1", verdict)
        self.assertNotIn("reviewer", verdict)

    def test_both_kinds_of_hold_are_counted_apart(self):
        root = self.plugin(manifest=helpers.good_manifest(name="test-plugin"), files={".env": "a=1\n"})
        verdict = report.verdict(self.run_rules(root))
        self.assertIn("a reviewer will read it first (1 hold)", verdict)
        self.assertIn("SubmitReady also holds 1", verdict)


class FlagMaskingTest(helpers.PluginTest):
    def commands(self):
        return ["tool --token %s" % PLAIN, "tool --api-key %s" % PLAIN, "tool --password '%s'" % PLAIN,
                "tool --client-secret %s" % PLAIN, "tool --github-token %s" % PLAIN,
                "cu" + "rl -u admin:%s https://example.com" % PLAIN,
                "tool -H 'Authorization: token %s'" % PLAIN]

    def test_space_separated_values_are_masked_in_every_format(self):
        for number, command in enumerate(self.commands()):
            with self.subTest(command=command.split()[1]):
                # $HOME makes B03 print the command as well as B01.
                hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": command + " $HOME"}]}]}}
                servers = {"mcpServers": {"x": {"command": "node",
                                                "args": ["--api-key", PLAIN, "$HOME"]}}}
                root = helpers.write_plugin(os.path.join(self.tmp, str(number)), files={
                    "hooks/hooks.json": json.dumps(hooks), ".mcp.json": json.dumps(servers)})
                found = {f.rule.id for f in self.run_rules(root).findings}
                self.assertLessEqual({"B01", "B03"}, found)
                for fmt in ("md", "text", "json"):
                    self.assertNotIn(PLAIN, run_cli(root, "--format", fmt)[1], fmt)


class RepositorySizeTest(helpers.PluginTest):
    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_l11_is_not_passed_when_git_cannot_list_the_repository(self):
        root = self.plugin()
        helpers.git_init(root)
        real = layout.run_git

        def fail_on_listing(args, cwd):
            if args == ["ls-files", "-z"]:
                raise OSError("no")
            return real(args, cwd)
        with mock.patch.object(layout, "run_git", fail_on_listing):
            res = self.run_rules(root)
        self.assertEqual(status(res, "L11"), "not_checked")


if __name__ == "__main__":
    unittest.main()
