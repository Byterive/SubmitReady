import json
import os
import unittest

from tests import helpers
from submitready.core import fixcopy
from submitready.core import safe_write


class FixCopyTest(helpers.PluginTest):
    def messy(self):
        m = helpers.good_manifest(hooks="./hooks/hooks.json")
        del m["icon"]
        return self.plugin(manifest=m, icon=False, files={
            ".DS_Store": b"\0\0\0\1Bud1",
            ".gitattributes": "* text=auto\ntests/ export-ignore\n",
            "bin/tool.sh": "#!/bin/sh\necho tool\n",
            ".claude-plugin/icon.png": helpers.png(32, 32),
            "hooks/hooks.json": json.dumps({"hooks": {}}),
            "skills/release-notes/SKILL.md": helpers.GOOD_SKILL + "\nRun " + helpers.PLUGIN_ROOT + "/bin/tool.sh\n",
        })

    def test_fixed_copy_fixes_what_it_can_and_leaves_the_original_alone(self):
        root = self.messy()
        os.chmod(os.path.join(root, "bin", "tool.sh"), 0o755)
        before = helpers.snapshot(root)
        dest = os.path.join(self.tmp, "fixed")
        changes = fixcopy.write_copy(root, dest)
        self.assertEqual(helpers.snapshot(root), before)
        self.assertFalse(os.path.exists(os.path.join(dest, ".DS_Store")))
        self.assertFalse(os.path.exists(os.path.join(dest, "bin")))
        self.assertTrue(os.path.isfile(os.path.join(dest, "scripts", "tool.sh")))
        if os.name == "posix":
            self.assertTrue(os.stat(os.path.join(dest, "scripts", "tool.sh")).st_mode & 0o100)
        with open(os.path.join(dest, ".gitattributes"), encoding="utf-8") as fh:
            self.assertNotIn("export-ignore", fh.read())
        with open(os.path.join(dest, "skills", "release-notes", "SKILL.md"), encoding="utf-8") as fh:
            self.assertIn("/scripts/tool.sh", fh.read())
        with open(os.path.join(dest, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            manifest = json.load(fh)
        self.assertNotIn("icon", manifest)
        self.assertNotIn("hooks", manifest)
        self.assertTrue(os.path.isfile(os.path.join(dest, ".claude-plugin", "icon.png")))
        self.assertTrue(any("moved bin/tool.sh" in c for c in changes))
        for rule_id in ("L03", "L04", "L08", "L17", "L27"):
            self.assertNoRule(dest, rule_id)

    def test_refuses_an_existing_folder(self):
        root = self.messy()
        dest = os.path.join(self.tmp, "exists")
        os.mkdir(dest)
        with self.assertRaises(safe_write.RefusedWrite):
            fixcopy.write_copy(root, dest)

    def test_refuses_a_folder_inside_the_plugin(self):
        root = self.messy()
        before = helpers.snapshot(root)
        with self.assertRaises(safe_write.RefusedWrite):
            fixcopy.write_copy(root, os.path.join(root, "fixed"))
        self.assertEqual(helpers.snapshot(root), before)

    def test_links_are_left_out(self):
        if not hasattr(os, "symlink"):
            self.skipTest("needs symbolic links")
        root = self.plugin()
        outside = helpers.put(self.tmp, "outside.txt", "private")
        os.symlink(outside, os.path.join(root, "notes.txt"))
        dest = os.path.join(self.tmp, "fixed")
        changes = fixcopy.write_copy(root, dest)
        self.assertFalse(os.path.lexists(os.path.join(dest, "notes.txt")))
        self.assertTrue(any("link notes.txt" in c for c in changes))

    def test_clean_plugin_copy_says_nothing_to_fix(self):
        m = helpers.good_manifest(icon="./.claude-plugin/icon.png")
        root = self.plugin(manifest=m, icon=False, files={".claude-plugin/icon.png": helpers.png(64, 64)})
        changes = fixcopy.write_copy(root, os.path.join(self.tmp, "fixed"))
        self.assertEqual(len(changes), 1)
        self.assertIn("nothing could be fixed", changes[0])

    def test_cli_fix_to_checks_the_copy(self):
        from tests.test_report_and_cli import run_cli
        root = self.messy()
        dest = os.path.join(self.tmp, "fixed")
        code, out, _ = run_cli(root, "--fix-to", dest, "--verified")
        self.assertEqual(code, 0, out)
        self.assertIn("## Fixed copy", out)


if __name__ == "__main__":
    unittest.main()
