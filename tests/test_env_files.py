"""Environment files (D8): flagged by name, never opened, never copied. All values here are fake."""
import builtins
import io
import os
import unittest
from unittest import mock

from tests import helpers
from tests.test_report_and_cli import run_cli
from submitready.core import layout

SECRET = "ghp_" + "Zz9" * 12  # shaped like a token, so B13 would report it if it read the file
SECRET_NAMES = (".env", ".env.local", ".ENV", "config/prod.env", ".envrc", ".dev.vars", "sub/.env/lib/x.py",
                ".env.production")
TEMPLATE_NAMES = (".env.example", ".env.sample", ".env.template", ".env.dist", "env.example", "example.env")
ORDINARY_NAMES = ("docs/environment.md", "env.d.ts", "scripts/setenv.txt", "docs/env/notes.md")


class Opened:
    """Record every file opened while the block runs."""

    def __enter__(self):
        self.paths = []
        real_os, real_io = os.open, builtins.open

        def os_open(path, *args, **kwargs):
            self.paths.append(str(path).replace("\\", "/"))
            return real_os(path, *args, **kwargs)

        def io_open(path, *args, **kwargs):
            self.paths.append(str(path).replace("\\", "/"))
            return real_io(path, *args, **kwargs)
        self.patches = [mock.patch("os.open", os_open), mock.patch("builtins.open", io_open),
                        mock.patch("io.open", io_open)]
        for p in self.patches:
            p.start()
        return self

    def __exit__(self, *exc):
        for p in self.patches:
            p.stop()


class NameTest(unittest.TestCase):
    def test_names(self):
        for rel in SECRET_NAMES:
            self.assertEqual(layout.env_kind(rel), "secret", rel)
        for rel in TEMPLATE_NAMES:
            self.assertEqual(layout.env_kind(rel), "template", rel)
        for rel in ORDINARY_NAMES:
            self.assertIsNone(layout.env_kind(rel), rel)


class EnvFileTest(helpers.PluginTest):
    def env_plugin(self, names=(".env", "config/prod.env", ".env.example")):
        return self.plugin(files={rel: "token=%s\n" % SECRET for rel in names})

    def test_a_secret_file_is_a_hold_and_a_template_a_warning(self):
        root = self.env_plugin()
        found = {f.path: f.severity for f in self.findings(root, "L31")}
        self.assertEqual(found, {".env": "hold", "config/prod.env": "hold", ".env.example": "warning"})
        self.assertEqual(run_cli(root)[0], 1)

    def test_one_finding_for_an_env_folder(self):
        root = self.plugin(files={".env/a": "x", ".env/b": "y"})
        self.assertRule(root, "L31", count=1)

    def test_no_env_file_is_ever_opened_printed_or_copied(self):
        root = self.env_plugin(SECRET_NAMES[:2] + ("config/prod.env", ".env.example"))
        dest = os.path.join(self.tmp, "fixed")
        before = helpers.snapshot(root)
        with Opened() as opened:
            outputs = [run_cli(root, "--format", fmt)[1] for fmt in ("md", "text", "json")]
            outputs.append(run_cli(root, "--fix-to", dest)[1])
        self.assertEqual([p for p in opened.paths if layout.env_kind(p.rsplit("/", 1)[-1])], [])
        for out in outputs:
            self.assertNotIn(SECRET, out)
            self.assertNotIn(SECRET[:4] + "...", out)
        copied = [rel for rel in helpers.snapshot(dest) if layout.env_kind(rel.replace(os.sep, "/"))]
        self.assertEqual(copied, [])
        self.assertIn("never opened or copied", outputs[-1])
        self.assertEqual(helpers.snapshot(root), before)

    def test_a_manifest_that_points_at_an_env_file(self):
        root = self.plugin(files={".env": "token=%s\n" % SECRET},
                           manifest=helpers.good_manifest(hooks="./.env", mcpServers="./config/../.env"))
        with Opened() as opened:
            res = self.run_rules(root)
        self.assertEqual([p for p in opened.paths if p.endswith("/.env")], [])
        self.assertTrue([c for c in res.checks if c["rule"] == "B01" and c["status"] == "not_checked"])

    def test_read_bytes_refuses_directly(self):
        root = self.env_plugin()
        self.assertIsNone(layout.read_bytes(root, ".env"))
        self.assertIsNone(layout.read_bytes(root, "config/../.env"))

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_an_ignored_env_file_is_not_flagged(self):
        root = self.plugin(files={".env": "x=1\n", ".gitignore": ".env\n"})
        helpers.git_init(root)
        self.assertNoRule(root, "L31")


if __name__ == "__main__":
    unittest.main()
