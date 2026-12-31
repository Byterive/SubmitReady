"""L28: files the directory accepts only from Verified organizations."""
import unittest

from tests import helpers


class RestrictedFilesTest(helpers.PluginTest):
    def test_plain_plugin_has_no_finding(self):
        root = self.plugin(files={"COPYING": "Notes.\n", ".gitignore": "*.log\n", "docs/a.yaml": "a: 1\n"})
        self.assertNoRule(root, "L28")

    def test_scripts_block_unless_verified(self):
        root = self.plugin(files={"scripts/run.py": "print(1)\n", "tools/go": "#!/bin/sh\n"})
        self.assertRule(root, "L28", "block", contains="scripts/run.py")
        self.assertRule(root, "L28", "block", contains="tools/go")
        self.assertNoRule(root, "L28", verified=True)

    def test_instruction_package_and_build_files_block(self):
        for rel in ("CLAUDE.md", "docs/agents.md", "package.json", "Makefile", ".npmrc", ".claude/settings.json",
                    ".claude/skills/x/SKILL.md"):
            with self.subTest(rel=rel):
                root = helpers.write_plugin(self.tmp + "/" + rel.replace("/", "_") + "d", files={rel: "x\n"})
                self.assertRule(root, "L28", "block", contains=rel)

    def test_unknown_type_is_a_warning(self):
        root = self.plugin(files={"config/app.toml": "a = 1\n"})
        self.assertRule(root, "L28", "warning", contains="app.toml")

    def test_notice_and_gitattributes_need_a_check(self):
        root = self.plugin(files={"NOTICE": "x\n", ".gitattributes": "* text=auto\n"})
        self.assertRule(root, "L28", "warning", contains="NOTICE")

    def test_binary_and_active_svg_block(self):
        root = self.plugin(files={"data/x.bin": b"\0\1\2", "assets/a.svg": "<svg><script/></svg>\n",
                                  "assets/b.svg": "<svg><rect/></svg>\n"})
        self.assertRule(root, "L28", "block", contains="data/x.bin")
        self.assertRule(root, "L28", "block", contains="assets/a.svg")
        self.assertFalse(any("b.svg" in f.detail for f in self.findings(root, "L28")))

    def test_non_image_total_over_500_kib_blocks(self):
        root = self.plugin(files={"docs/%d.md" % i: "word " * 30000 for i in range(4)})
        self.assertRule(root, "L28", "block", contains="500 KiB")


if __name__ == "__main__":
    unittest.main()
