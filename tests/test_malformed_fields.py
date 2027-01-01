"""Fields of the wrong type in hooks and server configuration, and .gitattributes above the plugin."""
import io
import json
import os
import unittest
from unittest import mock

from submitready.core import layout
from tests import helpers
from tests.test_reliability import status

BAD_HEADERS = ("x", ["Authorization: x"], 5, True)


def http_hook(**fields):
    return json.dumps({"hooks": {"Stop": [{"hooks": [dict({"type": "http", "url": "https://example.com"}, **fields)]}]}})


def server(**cfg):
    return json.dumps({"mcpServers": {"s": cfg}})


def findings(res, rule):
    return [f for f in res.findings if f.rule.id == rule]


class MalformedFieldTest(helpers.PluginTest):
    def result(self, files, **kwargs):
        self.made = getattr(self, "made", 0) + 1  # one folder each, for the subtests
        return self.run_rules(helpers.write_plugin(os.path.join(self.tmp, str(self.made)), files=files, **kwargs))

    def assertUnusable(self, res, rule):
        self.assertEqual(status(res, rule), "not_checked")
        self.assertEqual([f.severity for f in findings(res, "L32")], ["hold"])
        self.assertEqual([c["rule"] for c in res.checks if c["status"] == "error"], [])
        self.assertNotIn(res.exit_code(), (0, 4))

    def test_http_hook_headers_of_the_wrong_type(self):
        for value in BAD_HEADERS:
            with self.subTest(value=value):
                self.assertUnusable(self.result({"hooks/hooks.json": http_hook(headers=value)}), "B14")

    def test_inline_hook_headers_of_the_wrong_type(self):
        manifest = helpers.good_manifest(hooks=json.loads(http_hook(headers="x")))
        res = self.result({}, manifest=manifest)
        self.assertUnusable(res, "B14")

    def test_null_or_missing_headers_are_fine(self):
        for files in ({"hooks/hooks.json": http_hook(headers=None)}, {"hooks/hooks.json": http_hook()},
                      {".mcp.json": server(type="http", url="https://example.com", headers=None)}):
            with self.subTest(files=files):
                res = self.result(files)
                self.assertEqual(status(res, "B14"), "passed")
                self.assertEqual(findings(res, "L32"), [])

    def test_header_values_that_are_not_text_do_not_crash(self):
        res = self.result({"hooks/hooks.json": http_hook(headers={"X-A": 5, "X-B": None, "X-C": ["$TOKEN"]})})
        self.assertNotEqual(status(res, "B14"), "error")

    def test_server_headers_of_the_wrong_type(self):
        for value in BAD_HEADERS:
            with self.subTest(value=value):
                cfg = server(type="http", url="https://example.com", headers=value)
                res = self.result({".mcp.json": cfg})
                self.assertUnusable(res, "B13")
                self.assertEqual(status(res, "B14"), "not_checked")

    def test_server_env_of_the_wrong_type(self):
        res = self.result({".mcp.json": server(command="node", env=["PATH=/tmp"])})
        self.assertUnusable(res, "B19")

    def test_server_args_of_the_wrong_type(self):
        for value in (helpers.NPX + " -y tool@latest", 5, {"a": 1}, [{"a": 1}]):
            with self.subTest(value=value):
                res = self.result({".mcp.json": server(command=helpers.NPX, args=value)})
                self.assertUnusable(res, "B07")

    def test_a_server_that_is_not_an_object(self):
        res = self.result({".mcp.json": json.dumps({"mcpServers": {"s": "node server.js"}})})
        self.assertUnusable(res, "B02")

    def test_a_schema_key_without_mcp_servers_is_not_a_server(self):
        res = self.result({".mcp.json": json.dumps({"$schema": "https://example.com/s.json"})})
        self.assertEqual(findings(res, "L32"), [])


@unittest.skipUnless(helpers.has_git(), "needs git")
class ParentGitattributesTest(helpers.PluginTest):
    def nested(self, attributes):
        top = os.path.join(self.tmp, "repo")
        root = helpers.write_plugin(top)
        if attributes is not None:
            helpers.put(top, ".gitattributes", attributes)
        helpers.git_init(top)
        return root

    def unreadable(self, name):
        real = io.open

        def fake(path, *args, **kwargs):
            if os.path.basename(str(path)) == name:
                raise PermissionError(13, "denied", str(path))
            return real(path, *args, **kwargs)
        return mock.patch("builtins.open", fake)

    def test_unreadable_is_not_checked_not_an_error(self):
        root = self.nested("*.md text\n")
        with self.unreadable(".gitattributes"):
            res = self.run_rules(root)
        self.assertEqual(status(res, "L08"), "not_checked")
        self.assertEqual([(p["path"], p["state"]) for p in res.problems], [("../.gitattributes", "unreadable")])
        self.assertEqual(res.exit_code(), 4)

    def test_missing_is_passed(self):
        res = self.run_rules(self.nested(None))
        self.assertEqual(status(res, "L08"), "passed")
        self.assertEqual(res.problems, [])

    def test_one_that_cannot_be_examined_is_unreadable(self):
        root = self.nested("*.md text\n")
        real = os.lstat

        def fake(path, *args, **kwargs):
            if os.path.basename(str(path)) == ".gitattributes":
                raise PermissionError(13, "denied", str(path))
            return real(path, *args, **kwargs)
        lay = layout.read_layout(root)
        with mock.patch("os.lstat", fake), mock.patch.object(layout, "read_layout", lambda root, walk=False: lay):
            res = self.run_rules(root)
        self.assertEqual(status(res, "L08"), "not_checked")


if __name__ == "__main__":
    unittest.main()
