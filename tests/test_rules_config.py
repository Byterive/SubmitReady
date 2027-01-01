"""B18 to B20, L29 and L30: hooks, server environment, tool approvals and manifest fields."""
import json
import unittest

from tests import helpers


class ConfigRulesTest(helpers.PluginTest):
    def test_broken_hooks_file_blocks(self):
        root = self.plugin(files={"hooks/hooks.json": "{"})
        self.assertRule(root, "B18", "block", contains="can't be parsed")

    def test_http_hook_needs_https(self):
        hooks = {"hooks": {"Stop": [{"hooks": [{"type": "http", "url": "http://example.com"}]}]}}
        root = self.plugin(files={"hooks/hooks.json": json.dumps(hooks)})
        self.assertRule(root, "B18", "block", contains="not https")

    def test_server_env_warns(self):
        mcp = {"mcpServers": {"s": {"command": helpers.NPX, "env": {"NODE_OPTIONS": "x"}}}}
        root = self.plugin(files={".mcp.json": json.dumps(mcp)})
        self.assertRule(root, "B19", "warning", contains="NODE_OPTIONS")

    def test_wide_tool_approval_beside_install_blocks(self):
        skill = "---\nname: x\ndescription: Does x.\nallowed-tools: Read, Bash\n---\n\nDo x.\n"
        root = self.plugin(files={"skills/x/SKILL.md": skill, "package.json": "{}", "package-lock.json": "{}"})
        self.assertRule(root, "B20", "block", contains="Bash")

    def test_tool_approval_without_install_is_fine(self):
        skill = "---\nname: x\ndescription: Does x.\nallowed-tools: Bash\n---\n\nDo x.\n"
        self.assertNoRule(self.plugin(files={"skills/x/SKILL.md": skill}), "B20")

    def test_unrecognized_fields_warn_and_listing_fields_are_noted(self):
        m = helpers.good_manifest(madeUp=1, supportUrl="https://example.com")
        root = self.plugin(manifest=m)
        self.assertRule(root, "L29", "warning", contains="madeUp")
        self.assertRule(root, "L29", "note", contains="supportUrl")
        self.assertRule(root, "L30", "warning")

    def test_icon_location(self):
        self.assertRule(self.plugin(), "L17", "note", contains="assets/icon.png")
        m = helpers.good_manifest(icon="./.claude-plugin/icon.png")
        root = helpers.write_plugin(self.tmp + "/moved", manifest=m, icon=False,
                                    files={".claude-plugin/icon.png": helpers.png(64, 64)})
        self.assertNoRule(root, "L17")

    def test_icon_in_claude_plugin_needs_no_field(self):
        m = helpers.good_manifest()
        del m["icon"]
        root = self.plugin(manifest=m, icon=False, files={".claude-plugin/icon.png": helpers.png(64, 64)})
        self.assertNoRule(root, "L17")
        self.assertNoRule(root, "L30")

    def test_policy_words_warn(self):
        root = self.plugin(files={"docs/use.md": "Copy " + "CLAUDE" + ".md and read $" + "HOME first.\n"})
        self.assertRule(root, "B21", "warning", contains="agent file name")
        self.assertRule(root, "B21", "warning", contains="variable")

    def test_plain_text_and_web_addresses_are_not_flagged(self):
        root = self.plugin(files={"docs/use.md": "See https://byterive.com for more.\n"})
        self.assertNoRule(root, "B21")


if __name__ == "__main__":
    unittest.main()
