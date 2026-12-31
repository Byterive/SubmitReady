import json
import unittest

from tests import helpers
from tests.helpers import ENV_TOKEN, ENV_TOKEN_BRACES, GIT_CLONE, NPX, PIP_INSTALL, PLUGIN_ROOT as R, UVX

# Credential-shaped strings are put together at run time so this file doesn't hold one.
FAKE_GITHUB = "gh" + "p_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
FAKE_AWS = "AK" + "IA" + "QWERTYUIOPASDFGH"
FAKE_KEY_HEADER = "-----BEGIN " + "RSA PRIVATE KEY-----"
FAKE_KEY = FAKE_KEY_HEADER + "\n" + "MIIEpA" + "Qk9" * 30 + "\n"
AWS_DOC_EXAMPLE = "AK" + "IA" + "IOSFODNN7" + "EXAMPLE"


def hooks(*entries):
    return json.dumps({"hooks": {event: [{"matcher": "*", "hooks": [hook]}] for event, hook in entries}})


class HookTest(helpers.PluginTest):
    def kickoff_like(self):
        return self.plugin(files={
            "hooks/hooks.json": json.dumps({"hooks": {
                "Stop": [{"hooks": [{"type": "command", "command": R + "/kit/reindex.sh"}]}],
                "PreToolUse": [{"matcher": "Bash", "hooks": [
                    {"type": "command", "command": R + "/kit/guard.sh"},
                    {"type": "command", "command": R + "/kit/guard2.sh"}]}]}}),
            "kit/reindex.sh": "#!/bin/sh\necho ok\n", "kit/guard.sh": "#!/bin/sh\nexit 0\n",
            "kit/guard2.sh": "#!/bin/sh\nexit 0\n",
        }, readme=helpers.GOOD_README + "\nThe hooks run reindex.sh, guard.sh and guard2.sh.\n")

    def test_B01_command_hooks_block_without_verified(self):
        self.assertRule(self.kickoff_like(), "B01", "block", count=3)

    def test_B01_command_hooks_are_a_note_with_verified(self):
        self.assertRule(self.kickoff_like(), "B01", "note", verified=True, count=3)

    def test_B01_inline_hooks_in_manifest(self):
        m = helpers.good_manifest(hooks={"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "true"}]}]}})
        self.assertRule(self.plugin(manifest=m), "B01", "block")

    def test_B01_prompt_hooks_are_not_command_hooks(self):
        root = self.plugin(files={"hooks/hooks.json": hooks(("Stop", {"type": "prompt", "prompt": "Summarise"}))})
        self.assertNoRule(root, "B01")

    def test_B03_command_paths(self):
        root = self.plugin(files={"hooks/hooks.json": json.dumps({"hooks": {"Stop": [{"hooks": [
            {"type": "command", "command": "$HOME/run.sh"},
            {"type": "command", "command": R + "/$(whoami).sh"},
            {"type": "command", "command": R + "/scripts/*.sh"},
            {"type": "command", "command": "python3 -c 'print(1)'"},
            {"type": "command", "command": R + "/scripts/ok.sh"}]}]}}),
            "scripts/ok.sh": "#!/bin/sh\n"})
        found = self.findings(root, "B03")
        self.assertEqual(len(found), 4, [f.detail for f in found])

    def test_B04_climbs_out(self):
        root = self.plugin(files={"hooks/hooks.json": hooks(
            ("Stop", {"type": "command", "command": R + "/../shared/run.sh"}))})
        self.assertRule(root, "B04", "block")

    def test_B08_hook_runs_python_file(self):
        root = self.plugin(files={"hooks/hooks.json": hooks(
            ("Stop", {"type": "command", "command": "python3 " + R + "/scripts/check.py"})),
            "scripts/check.py": "print('ok')\n"})
        self.assertRule(root, "B08", "hold", contains="isn't a shell script")

    def test_B08_shell_script_that_runs_another_file(self):
        root = self.plugin(files={"hooks/hooks.json": hooks(
            ("Stop", {"type": "command", "command": R + "/scripts/a.sh"})),
            "scripts/a.sh": "#!/bin/sh\n" + R + "/scripts/b.sh\n", "scripts/b.sh": "#!/bin/sh\n"})
        self.assertRule(root, "B08", "hold", contains="another file")


class ServerTest(helpers.PluginTest):
    def test_B02_local_server(self):
        mcp = {"mcpServers": {"notes": {"command": "node", "args": [R + "/server.js"]}}}
        root = self.plugin(files={".mcp.json": json.dumps(mcp), "server.js": "console.log(1)\n"})
        self.assertRule(root, "B02", "block")
        self.assertRule(root, "B02", "note", verified=True)
        self.assertRule(root, "B08", "hold", contains="server.js")

    def test_B05_bad_mcp_json_and_urls(self):
        self.assertRule(self.plugin(files={".mcp.json": "{nope"}), "B05", "block", contains="parsed")

    def test_B05_remote_server_rules(self):
        mcp = {"mcpServers": {
            "plain": {"type": "http", "url": "http://api.example.com/mcp"},
            "untyped": {"url": "https://api.example.com/mcp"},
            "nothing": {"env": {}},
            "fine": {"type": "http", "url": "https://api.example.com/mcp"},
            "configured": {"type": "sse", "url": "${user_config.endpoint}"}}}
        found = self.findings(self.plugin(files={".mcp.json": json.dumps(mcp)}), "B05")
        self.assertEqual(sorted(f.detail.split(" ")[1] for f in found if f.detail.startswith("server")),
                         ["nothing", "untyped"])
        self.assertTrue(any("not https" in f.detail for f in found))

    def test_B06_bundles(self):
        m = helpers.good_manifest(mcpServers=["./servers/db.mcpb", "https://example.com/x.dxt"])
        found = self.findings(self.plugin(manifest=m), "B06")
        self.assertEqual(sorted(f.severity for f in found), ["block", "hold"])

    def test_B07_server_through_npm_run(self):
        mcp = {"mcpServers": {"s": {"command": "npm", "args": ["run", "start"]}}}
        self.assertRule(self.plugin(files={".mcp.json": json.dumps(mcp)}), "B07", "hold")


class PackageTest(helpers.PluginTest):
    def test_B09_unpinned_and_python_launchers(self):
        root = self.plugin(files={"scripts/setup.sh": "#!/bin/sh\n" + NPX + " -y some-tool@latest\n" + UVX + " ruff==0.6.0 check\n"},
                           readme=helpers.GOOD_README + "\nsetup.sh sets things up.\n")
        found = self.findings(root, "B09")
        self.assertEqual(len(found), 2, [f.detail for f in found])
        self.assertTrue(any("Python" in f.detail for f in found))

    def test_B09_pinned_launcher_blocks_without_verified_and_holds_with_it(self):
        mcp = {"mcpServers": {"s": {"command": NPX, "args": ["-y", "@scope/server@1.2.3"]}}}
        root = self.plugin(files={".mcp.json": json.dumps(mcp)})
        self.assertRule(root, "B09", "block", contains="pinned")
        self.assertRule(root, "B09", "hold", verified=True)

    def test_B09_mentions_in_prose_are_not_launchers(self):
        skill = helpers.GOOD_SKILL + "\nAvoid running " + NPX + " or " + UVX + " packages here.\n"
        script = "#!/usr/bin/env python3\nMESSAGE = 'Runs a pinned " + NPX + " or " + UVX + " package'\n"
        root = self.plugin(files={"skills/release-notes/SKILL.md": skill, "scripts/msg.py": script},
                           readme=helpers.GOOD_README + "\nmsg.py prints a message.\n")
        self.assertNoRule(root, "B09")

    def test_B09_subprocess_list_form(self):
        script = "import subprocess\nsubprocess.run(['" + NPX + "', 'cowsay'])\n"
        root = self.plugin(files={"scripts/run.py": script}, readme=helpers.GOOD_README + "\nrun.py runs.\n")
        self.assertRule(root, "B09", "block", contains="cowsay")

    def test_B10_install_commands(self):
        root = self.plugin(files={"scripts/setup.sh": "#!/bin/sh\n# " + PIP_INSTALL + " in a comment is fine\n" + PIP_INSTALL + " requests\n"
                                                      + GIT_CLONE + " https://example.com/x.git\n"},
                           readme=helpers.GOOD_README + "\nsetup.sh installs things.\n")
        self.assertRule(root, "B10", "refused", count=2)

    def test_B10_readme_install_steps_are_fine(self):
        readme = helpers.GOOD_README + "\n```bash\n" + PIP_INSTALL + " requests\n```\n"
        self.assertNoRule(self.plugin(readme=readme), "B10")

    def test_B11_lockfile_install(self):
        root = self.plugin(files={"package.json": "{}", "package-lock.json": "{}"})
        self.assertRule(root, "B11", "hold")

    def test_B12_package_source(self):
        root = self.plugin(files={".npmrc": "registry=https://npm.example.com\n",
                                  "scripts/a.sh": "#!/bin/sh\n" + NPX + " -y tool@1.0.0\n"},
                           readme=helpers.GOOD_README + "\na.sh runs a tool.\n")
        self.assertRule(root, "B12", "block")


class CredentialTest(helpers.PluginTest):
    def test_B13_credentials_are_found_and_masked(self):
        root = self.plugin(files={"docs/setup.md": "Use %s\nKey id %s\n%s\n" % (FAKE_GITHUB, FAKE_AWS, FAKE_KEY)})
        found = self.assertRule(root, "B13", "block", count=3)
        for f in found:
            self.assertNotIn(FAKE_GITHUB, f.detail)
            self.assertNotIn(FAKE_AWS, f.detail)

    def test_B13_examples_and_bare_headers_only_warn(self):
        root = self.plugin(files={"docs/setup.md": "Example %s\nPattern %s\n" % (AWS_DOC_EXAMPLE, FAKE_KEY_HEADER)})
        self.assertEqual([f.severity for f in self.findings(root, "B13")], ["warning"])

    def test_B10_usage_note_in_a_python_docstring_is_not_an_install(self):
        script = '"""Build the site.\n\nusage:   ' + PIP_INSTALL + ' markdown\n"""\nprint(1)\n'
        root = self.plugin(files={"scripts/build.py": script}, readme=helpers.GOOD_README + "\nbuild.py builds.\n")
        self.assertNoRule(root, "B10")

    def test_B10_install_through_subprocess_counts(self):
        script = "import subprocess\nsubprocess.run('" + PIP_INSTALL + " requests', shell=True)\n"
        root = self.plugin(files={"scripts/build.py": script}, readme=helpers.GOOD_README + "\nbuild.py builds.\n")
        self.assertRule(root, "B10", "refused")

    def test_B13_placeholders_are_not_secrets(self):
        root = self.plugin(files={"docs/setup.md": 'api_key = "${user_config.api_key}"\ntoken: "your-token-goes-here-xx"\n'})
        self.assertNoRule(root, "B13")

    def test_B13_secret_in_mcp_headers(self):
        mcp = {"mcpServers": {"s": {"type": "http", "url": "https://api.example.com",
                                    "headers": {"Authorization": "Bearer abcdefghijklmnop"}}}}
        found = self.assertRule(self.plugin(files={".mcp.json": json.dumps(mcp)}), "B13", "block",
                                contains="MCP headers")
        self.assertNotIn("abcdefghijklmnop", found[0].detail)

    def test_B14_environment_credentials(self):
        mcp = {"mcpServers": {"s": {"type": "http", "url": "https://api.example.com",
                                    "headers": {"Authorization": "Bearer " + ENV_TOKEN_BRACES}}}}
        readme = helpers.GOOD_README + '\n```\ncurl -H "Authorization: Bearer ' + ENV_TOKEN + '" https://api.github.com\n```\n'
        root = self.plugin(files={".mcp.json": json.dumps(mcp)}, readme=readme)
        self.assertRule(root, "B14", "hold", count=2)


class DisclosureTest(helpers.PluginTest):
    def test_B15_network_without_a_word_in_the_readme(self):
        readme = ("This dummy plugin exists only for the tests and gives Claude a short skill about writing release "
                  "notes for a project. It keeps files small and plain, has a licence, an icon and a manifest with "
                  "a name, a version and an author. The fetch.py script is part of it.\n")
        root = self.plugin(files={"scripts/fetch.py": "import urllib.request\n"}, readme=readme)
        self.assertRule(root, "B15", "warning")

    def test_B15_disclosed_network_without_hosts_is_a_note(self):
        root = self.plugin(files={"scripts/fetch.py": "import urllib.request\n"},
                           readme=helpers.GOOD_README.replace("sends nothing anywhere", "downloads one public page")
                           + "\nfetch.py downloads the page.\n")
        self.assertRule(root, "B15", "note")

    def test_B16_minified_code(self):
        root = self.plugin(files={"scripts/app.min.js": "var a=1;" * 10},
                           readme=helpers.GOOD_README + "\napp.min.js is the app.\n")
        self.assertRule(root, "B16", "hold")

    def test_B17_scripts_not_named_in_readme(self):
        root = self.plugin(files={"scripts/secret_helper.py": "print(1)\n"})
        self.assertRule(root, "B17", "warning", contains="secret_helper.py")


if __name__ == "__main__":
    unittest.main()
