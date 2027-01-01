"""Dummy plugins shaped like the five Byterive plugins the directory sent back in December 2026.

The shapes copy only what mattered to the directory: none of the five set an icon field in
plugin.json (their images sat in .claude-plugin/icon.png), and kickoff had three command hooks.
Everything else is made-up content.
"""
import json
import os
import unittest

from tests import helpers
from submitready.core import fixcopy

R = helpers.PLUGIN_ROOT


def shaped(base, name, extra_files=None, hooks=None):
    manifest = helpers.good_manifest(name=name, displayName=name.title())
    del manifest["icon"]
    files = {".claude-plugin/icon.png": helpers.png(48, 48)}
    files.update(extra_files or {})
    if hooks:
        files["hooks/hooks.json"] = json.dumps({"hooks": hooks})
    return helpers.write_plugin(os.path.join(base, name), manifest=manifest, icon=False, files=files,
                                readme=helpers.GOOD_README + "\nThe hooks, if any, run guard.sh and reindex.sh.\n")


SHAPES = {
    "game-craft-2d": {"extra_files": {"skills/2d-game-feel/SKILL.md": "---\nname: 2d-game-feel\ndescription: x\n---\n"}},
    "idea2spec": {"extra_files": {"skills/spec/SKILL.md": "---\nname: spec\ndescription: x\n---\n"}},
    "kickoff": {"extra_files": {"kit/reindex.sh": "#!/bin/sh\n", "kit/guard.sh": "#!/bin/sh\n"},
                "hooks": {"Stop": [{"hooks": [{"type": "command", "command": R + "/kit/reindex.sh"}]}],
                          "PreToolUse": [{"matcher": "Bash", "hooks": [
                              {"type": "command", "command": R + "/kit/guard.sh --bash"},
                              {"type": "command", "command": R + "/kit/guard.sh --write"}]}]}},
    "guidebook": {"extra_files": {"skills/style/SKILL.md": "---\nname: style\ndescription: x\n---\n"}},
    "cachepulse": {"extra_files": {"skills/cache/SKILL.md": "---\nname: cache\ndescription: x\n---\n"}},
}


class RejectedShapesTest(helpers.PluginTest):
    def build(self, name):
        return shaped(self.tmp, name, **SHAPES[name])

    def test_no_shape_is_warned_about_its_icon(self):
        # Sent back before for the icon, but on 31 December 2026 the portal took
        # .claude-plugin/icon.png without an icon field.
        for name in SHAPES:
            with self.subTest(plugin=name):
                self.assertNoRule(self.build(name), "L17")

    def test_kickoff_command_hooks_block(self):
        root = self.build("kickoff")
        self.assertRule(root, "B01", "block", count=3)
        self.assertEqual(self.run_rules(root).exit_code(), 2)

    def test_the_four_without_hooks_have_nothing_that_blocks(self):
        for name in ("game-craft-2d", "idea2spec", "guidebook", "cachepulse"):
            with self.subTest(plugin=name):
                self.assertEqual(self.run_rules(self.build(name)).exit_code(), 0)

    def test_fixed_copies_need_no_icon_field(self):
        for name in SHAPES:
            with self.subTest(plugin=name):
                root = self.build(name)
                before = helpers.snapshot(root)
                dest = os.path.join(self.tmp, name + "-fixed")
                fixcopy.write_copy(root, dest)
                self.assertEqual(helpers.snapshot(root), before)
                self.assertNoRule(dest, "L17")
                with open(os.path.join(dest, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
                    self.assertNotIn("icon", json.load(fh))

    def test_fixed_kickoff_still_needs_its_hooks_removed_by_hand(self):
        root = self.build("kickoff")
        dest = os.path.join(self.tmp, "kickoff-fixed")
        fixcopy.write_copy(root, dest)
        self.assertRule(dest, "B01", "block", count=3)


if __name__ == "__main__":
    unittest.main()
