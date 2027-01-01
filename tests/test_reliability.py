"""Crashed rules (D1), broken configuration (D2) and unreadable files (D3) never pass silently."""
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

from tests import helpers
from submitready.core import engine
from submitready.core import layout

WINDOWS = os.name == "nt"
POSIX_USER = not WINDOWS and os.geteuid() != 0


def status(result, rule_id):
    found = [c for c in result.checks if c["rule"] == rule_id]
    assert len(found) == 1, (rule_id, found)
    return found[0]["status"]


def unreadable(name):
    """Make every attempt to open a file called name fail, as a permission problem would."""
    real = os.open

    def fake(path, *args, **kwargs):
        if os.path.basename(str(path)) == name:
            raise PermissionError(13, "Permission denied")
        return real(path, *args, **kwargs)
    return mock.patch("os.open", fake)


def crashing_rule(exc, before=()):
    def check(ctx):
        for item in before:
            yield item
        raise exc
    return engine.Rule("Z9", "crashes", "block", "s", "f", check)


class CrashedRuleTest(helpers.PluginTest):
    def test_a_crash_is_an_error_status_and_exit_4(self):
        res = engine.run(self.plugin(), rules=[crashing_rule(KeyError("odd"))])
        self.assertEqual(status(res, "Z9"), "error")
        self.assertEqual(res.exit_code(), 4)

    def test_findings_made_before_the_crash_are_kept(self):
        res = engine.run(self.plugin(), rules=[crashing_rule(KeyError("odd"), before=["a real problem"])])
        self.assertIn("a real problem", [f.detail for f in res.findings])
        self.assertEqual(res.exit_code(), 2)

    def test_the_diagnostic_never_repeats_the_exception_message(self):
        secret = "hunter2-" + "private-value"
        res = engine.run(self.plugin(), rules=[crashing_rule(ValueError(secret))])
        text = json.dumps(res.as_dict())
        self.assertNotIn(secret, text)
        self.assertIn("ValueError", text)

    def test_an_http_hook_with_text_headers(self):
        hooks = {"hooks": {"Stop": [{"hooks": [{"type": "http", "url": "https://example.com", "headers": "x"}]}]}}
        res = self.run_rules(self.plugin(files={"hooks/hooks.json": json.dumps(hooks)}))
        # Until Phase 2 this crashed the rule ("error"); now it is reported and the rule is not_checked.
        self.assertEqual(status(res, "B14"), "not_checked")
        self.assertEqual(res.exit_code(), 1)

    def test_every_rule_has_one_status(self):
        res = self.run_rules(self.plugin())
        self.assertEqual(len(res.checks), res.rules_run)
        self.assertEqual(sorted(c["rule"] for c in res.checks), sorted(engine.REGISTRY))
        self.assertLessEqual({c["status"] for c in res.checks}, set(engine.STATUSES))
        self.assertEqual(status(res, "L15"), "passed")
        self.assertEqual(status(res, "B18"), "not_applicable")
        self.assertEqual(res.exit_code(), 0)


class BrokenConfigTest(helpers.PluginTest):
    def with_manifest(self, files=None, **extra):
        return self.plugin(manifest=helpers.good_manifest(**extra), files=files)

    def test_referenced_files_that_are_not_json(self):
        root = self.with_manifest(files={"config/h.json": "{ not json", "config/m.json": "{ nor this"},
                                  hooks="./config/h.json", mcpServers="./config/m.json")
        found = self.findings(root, "L32")
        self.assertEqual(sorted(f.path for f in found), ["config/h.json", "config/m.json"])
        res = self.run_rules(root)
        self.assertEqual(status(res, "B01"), "not_checked")
        self.assertEqual(status(res, "B02"), "not_checked")
        self.assertNotEqual(res.exit_code(), 0)

    def test_one_file_named_twice_is_reported_once(self):
        root = self.with_manifest(files={"c.json": "{"}, hooks="./c.json", mcpServers="./c.json")
        self.assertRule(root, "L32", count=1)

    def test_missing_referenced_file(self):
        root = self.with_manifest(hooks="./config/nowhere.json")
        self.assertRule(root, "L32", contains="not in the plugin")
        self.assertEqual(status(self.run_rules(root), "B01"), "not_checked")

    def test_wrong_shapes(self):
        for name, value in (("list", "[]"), ("events", '{"hooks": {"Stop": {}}}')):
            with self.subTest(name):
                root = helpers.write_plugin(os.path.join(self.tmp, name), files={"c.json": value},
                                            manifest=helpers.good_manifest(hooks="./c.json"))
                self.assertRule(root, "L32")
        root = helpers.write_plugin(os.path.join(self.tmp, "mcp"), files={".mcp.json": "[]"})
        self.assertRule(root, "L32", contains="object")

    def test_hooks_json_is_reported_by_b18_only(self):
        root = self.plugin(files={"hooks/hooks.json": "{"})
        self.assertRule(root, "B18", "block")
        self.assertNoRule(root, "L32")
        self.assertEqual(status(self.run_rules(root), "B01"), "not_checked")

    def test_mcp_json_is_reported_by_b05_only(self):
        root = self.plugin(files={".mcp.json": "{"})
        self.assertRule(root, "B05", "block")
        self.assertNoRule(root, "L32")
        self.assertEqual(status(self.run_rules(root), "B02"), "not_checked")

    def test_very_deep_json_does_not_crash_the_run(self):
        deep = "[" * 100000 + "]" * 100000
        root = self.with_manifest(files={"c.json": deep}, hooks="./c.json")
        self.assertRule(root, "L32")
        root = helpers.write_plugin(os.path.join(self.tmp, "m"), manifest=deep)
        res = self.run_rules(root)
        self.assertEqual(res.exit_code(), 2)
        self.assertEqual(status(res, "L18"), "not_checked")

    def test_manifest_rules_are_not_checked_without_a_manifest(self):
        res = self.run_rules(self.plugin(manifest="{ broken"))
        self.assertEqual(status(res, "L02"), "failed")
        for rule_id in ("L18", "L22", "B01"):
            self.assertEqual(status(res, rule_id), "not_checked", rule_id)


class BlameTest(helpers.PluginTest):
    def test_an_unreadable_mcp_file_is_charged_to_server_checks_only(self):
        root = self.plugin(files={".mcp.json": "{}", "hooks/hooks.json": '{"hooks": {}}'})
        with unreadable(".mcp.json"):
            res = self.run_rules(root)
        self.assertEqual(status(res, "B02"), "not_checked")
        self.assertEqual(status(res, "B18"), "passed")
        self.assertEqual(status(res, "B11"), "not_applicable")


class NoGitTest(helpers.PluginTest):
    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_a_checkout_without_a_usable_git_is_incomplete(self):
        root = self.plugin()
        helpers.git_init(root)
        with mock.patch.object(layout, "find_git", lambda avoid: None):
            res = self.run_rules(root)
        for rule_id in ("L07", "L08", "L09"):
            self.assertEqual(status(res, rule_id), "not_checked", rule_id)
        self.assertEqual(res.exit_code(), 4)


class UnreadableFileTest(helpers.PluginTest):
    def test_an_unreadable_file_makes_the_checks_that_need_it_incomplete(self):
        root = self.plugin(files={"docs/secretive.md": "words\n"})
        with unreadable("secretive.md"):
            res = self.run_rules(root)
        self.assertEqual(status(res, "B13"), "not_checked")
        self.assertEqual(status(res, "L14"), "not_checked")  # the second reader sees it too
        self.assertIn(("docs/secretive.md", "unreadable"), [(p["path"], p["state"]) for p in res.problems])
        self.assertEqual(res.exit_code(), 4)

    def test_an_unreadable_manifest_is_not_called_missing(self):
        root = self.plugin()
        with unreadable("plugin.json"):
            res = self.run_rules(root)
        self.assertEqual([f for f in res.findings if f.rule.id in ("L01", "L02")], [])
        self.assertEqual(res.exit_code(), 4)

    def test_an_unreadable_hooks_file_is_not_called_invalid(self):
        root = self.plugin(files={"hooks/hooks.json": '{"hooks": {}}'})
        with unreadable("hooks.json"):
            res = self.run_rules(root)
        self.assertEqual([f for f in res.findings if f.rule.id == "B18"], [])
        self.assertEqual(status(res, "B18"), "not_checked")

    def test_an_unlistable_folder(self):
        root = self.plugin(files={"locked/a.md": "x\n"})
        real = os.scandir

        def fake(path=".", *args):
            if os.path.basename(str(path)) == "locked":
                raise PermissionError(13, "Permission denied", str(path))
            return real(path, *args)
        with mock.patch("os.scandir", fake), mock.patch.object(layout, "git_top", lambda root: None):
            res = self.run_rules(root)
        self.assertIn(("locked", "unreadable"), [(p["path"], p["state"]) for p in res.problems])
        self.assertEqual(res.exit_code(), 4)

    @unittest.skipUnless(POSIX_USER and helpers.has_git(), "needs POSIX permissions, not root, and git")
    def test_real_permissions(self):
        root = self.plugin(files={"locked/a.md": "x\n", "docs/b.md": "x\n"})
        helpers.git_init(root)
        for rel in ("locked", "docs/b.md"):
            path = os.path.join(root, rel)
            os.chmod(path, 0)
            self.addCleanup(os.chmod, path, 0o755)
        res = self.run_rules(root)
        paths = [p["path"] for p in res.problems if p["state"] == "unreadable"]
        self.assertIn("docs/b.md", paths)
        self.assertIn("locked", paths)
        self.assertEqual(res.exit_code(), 4)


if __name__ == "__main__":
    unittest.main()
