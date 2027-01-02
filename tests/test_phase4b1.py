"""Phase 4B.1: component paths, headersHelper and monitor commands, server names and types, indented code."""
import json
import os
import types
import unittest

from submitready import api
from submitready.core import engine
from submitready.rules import catalogue, load, manifest as manifest_rules, runtime
from tests import helpers

ROOT = helpers.PLUGIN_ROOT
OPTION = "${" + "user_config.token}"
PIPE = "| " + "sh"  # split so that this file does not read as a piped download
CURL = "cu" + "rl -s https://example.org/x.sh "
URL = "https://example.com/mcp"
REMOTE = {"type": "http", "url": URL}
NODE_HELPER = "node " + ROOT + "/helper.js"
SKILL = "---\ndescription: Say hi.\n---\n\nSay hi.\n"
WORDS = " ".join(["word"] * 45)


def servers(**found):
    return json.dumps({"mcpServers": found})


def helper(command):
    return {".mcp.json": servers(api=dict(REMOTE, headersHelper=command))}


def monitors(command, **extra):
    return json.dumps([dict({"name": "watch", "description": "Watch.", "command": command}, **extra)])


class Case(helpers.PluginTest):
    def build(self, files=None, **kwargs):
        self.count = getattr(self, "count", 0) + 1
        return helpers.write_plugin(os.path.join(self.tmp, str(self.count)), files=files or {}, **kwargs)

    def result(self, rule_id, files=None, verified=False, **kwargs):
        return engine.run(self.build(files, **kwargs), engine.Options(verified), [load()[rule_id]])

    def got(self, rule_id, files=None, **kwargs):
        """(result word, key) of each finding."""
        return [(f.severity, f.key) for f in self.result(rule_id, files, **kwargs).findings]

    def keys(self, rule_id, **fields):
        return [k for _, k in self.got(rule_id, manifest=helpers.good_manifest(**fields))]

    def status(self, rule_id, files=None, **kwargs):
        return self.result(rule_id, files, **kwargs).checks[0]["status"]


class PathFormTest(Case):
    def test_themes_monitors_and_command_sources_are_read(self):
        for fields, expected in (
                ({"experimental": {"themes": "../shared"}}, "climbs-out:experimental.themes:../shared"),
                ({"experimental": {"themes": ["themes"]}}, "no-dot-slash:experimental.themes:themes"),
                ({"experimental": {"monitors": "/etc/m.json"}}, "absolute:experimental.monitors:/etc/m.json"),
                ({"themes": "../t"}, "climbs-out:themes:../t"),
                ({"monitors": "m.json"}, "no-dot-slash:monitors:m.json"),
                ({"commands": {"about": {"source": "../a.md"}}}, "climbs-out:commands.about.source:../a.md")):
            self.assertEqual(self.keys("L21", **fields), [expected], fields)

    def test_inline_values_and_evals_are_not_paths(self):
        fields = {"experimental": {"monitors": [{"name": "m", "command": "x", "description": "d"}], "evals": "evals"},
                  "commands": {"about": {"content": "Explain."}}, "hooks": {"hooks": {}}, "mcpServers": {},
                  "lspServers": {}}
        for rule_id in ("L21", "L35", "L36"):
            self.assertEqual(self.keys(rule_id, **fields), [], rule_id)


class MissingPathTest(Case):
    def test_every_kind_of_component_path(self):
        cases = [("skills", "./no/"), ("commands", "./no.md"), ("commands", ["./no/"]), ("agents", "./no.md"),
                 ("hooks", "./no.json"), ("mcpServers", "./no.json"), ("lspServers", "./no.json"),
                 ("outputStyles", "./no/"), ("workflows", "./no.js")]
        for key, value in cases:
            path = value[0] if isinstance(value, list) else value
            self.assertEqual(self.got("L35", manifest=helpers.good_manifest(**{key: value})),
                             [("block", "missing:%s:%s" % (key, path))], key)
        for field in ("themes", "monitors"):
            self.assertEqual(self.keys("L35", experimental={field: "./no.json"}),
                             ["missing:experimental.%s:./no.json" % field])
            self.assertEqual(self.keys("L35", **{field: "./no.json"}), ["missing:%s:./no.json" % field])
        self.assertEqual(self.keys("L35", commands={"about": {"source": "./no.md"}}),
                         ["missing:commands.about.source:./no.md"])

    def test_absent_default_folders_that_nobody_named_are_fine(self):
        self.assertEqual(self.got("L35", skill=False), [])
        self.assertEqual(self.status("L35", skill=False), "passed")

    def test_a_default_folder_that_is_named_and_absent_blocks(self):
        self.assertEqual(self.got("L35", skill=False, manifest=helpers.good_manifest(skills="./skills/")),
                         [("block", "missing:skills:./skills/")])

    def test_paths_that_are_there(self):
        files = {"commands/hi.md": SKILL, "themes/a.json": "{}"}
        for value in (".", "./", "./skills", "./skills/", "./skills/release-notes"):
            self.assertEqual(self.keys("L35", skills=value), [], value)
        self.assertEqual(self.got("L35", files, manifest=helpers.good_manifest(
            commands="./commands/hi.md", experimental={"themes": "./themes/"})), [])

    def test_bundle_addresses_environment_files_and_climbing_paths_are_left_to_other_rules(self):
        for fields in ({"mcpServers": "https://example.com/s.mcpb"}, {"hooks": "./.env"}, {"skills": "../no"},
                       {"skills": "./a/../no"}):
            self.assertEqual(self.keys("L35", **fields), [], fields)

    def test_a_missing_hook_file_is_also_still_held(self):
        manifest = helpers.good_manifest(hooks="./no.json")
        self.assertEqual([s for s, _ in self.got("L32", manifest=manifest)], ["hold"])
        self.assertEqual([s for s, _ in self.got("L35", manifest=manifest)], ["block"])

    def test_a_case_that_differs_is_missing(self):
        self.assertEqual(self.keys("L35", skills="./Skills/"), ["missing:skills:./Skills/"])

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_a_file_git_ignores_is_missing(self):
        root = self.build({"commands/hi.md": SKILL, ".gitignore": "commands/\n"},
                          manifest=helpers.good_manifest(commands="./commands/"))
        helpers.git_init(root)
        found = engine.run(root, rules=[load()["L35"]]).findings
        self.assertEqual(len(found), 1)
        self.assertIn("git ignores it", found[0].detail)

    def test_behind_a_link_is_not_called_missing(self):
        root = self.build()
        try:
            os.symlink(os.path.join(root, "skills"), os.path.join(root, "linked"), target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("this system can't make links")
        helpers.put(root, ".claude-plugin/plugin.json",
                    json.dumps(helpers.good_manifest(skills="./linked/release-notes")))
        self.assertEqual(engine.run(root, rules=[load()["L35"]]).findings, [])


class HeldPathTest(unittest.TestCase):
    def test_a_folder_holding_only_a_submodule_or_link_is_not_called_missing(self):
        for links, submodules in (([], ["ext/lib"]), (["ext/lib"], [])):
            ctx = types.SimpleNamespace(files=[], exists=lambda rel: False,
                                        layout=types.SimpleNamespace(links=links, submodules=submodules))
            for rel in ("ext", "ext/lib", "ext/lib/skill"):
                self.assertTrue(runtime._present(ctx, rel), rel)
            self.assertFalse(runtime._present(ctx, "other"))


class BackslashTest(Case):
    FILES = {"extra/hi.md": SKILL}

    def test_a_backslash_warns_and_the_file_is_not_called_missing(self):
        manifest = helpers.good_manifest(commands="./extra\\hi.md")
        self.assertEqual(self.got("L36", self.FILES, manifest=manifest),
                         [("warning", "backslash:commands:./extra\\hi.md")])
        self.assertEqual(self.got("L35", self.FILES, manifest=manifest), [])
        self.assertEqual(self.got("L21", self.FILES, manifest=manifest), [])

    def test_forward_slashes_do_not(self):
        self.assertEqual(self.got("L36", self.FILES, manifest=helpers.good_manifest(commands=["./extra/hi.md"])), [])

    def test_a_windows_style_start_also_fails_the_form_check(self):
        self.assertEqual(self.keys("L21", commands=".\\extra"), ["no-dot-slash:commands:.\\extra"])
        self.assertEqual(self.keys("L36", commands=".\\extra"), ["backslash:commands:.\\extra"])


class ServerNameAndTypeTest(Case):
    def test_each_reserved_name_warns_wherever_it_is_declared(self):
        for name in runtime.RESERVED_SERVER_NAMES:
            self.assertEqual(self.got("B26", {".mcp.json": servers(**{name: REMOTE})}),
                             [("warning", "name:%s" % name)])
        self.assertEqual(len(self.got("B26", manifest=helpers.good_manifest(mcpServers={"workspace": REMOTE}))), 1)

    def test_near_misses_do_not(self):
        for name in ("Workspace", "workspace2", "claude_preview", "anthropic-skills", "notes"):
            self.assertEqual(self.got("B26", {".mcp.json": servers(**{name: REMOTE})}), [], name)

    def test_an_sdk_server_says_why_it_is_blocked(self):
        for cfg in ({"type": "sdk", "name": "host"}, {"type": "sdk", "url": URL},
                    {"type": "sdk", "command": "host"}):
            found = self.result("B05", {".mcp.json": servers(host=cfg)}).findings
            self.assertEqual([(f.severity, f.key) for f in found], [("block", "sdk:host")], cfg)
            self.assertIn("only an SDK host application", found[0].detail)

    def test_other_servers_are_checked_as_before(self):
        self.assertEqual(self.got("B05", {".mcp.json": servers(a={"type": "http"})}),
                         [("block", "no-command-or-url:a")])
        self.assertEqual(self.got("B05", {".mcp.json": servers(a=REMOTE, b={"command": "x"})}), [])


class HeadersHelperTest(Case):
    def test_an_option_value_blocks(self):
        self.assertEqual(self.got("B27", helper("echo " + OPTION)), [("block", "helper:api")])
        self.assertEqual(self.got("B03", helper("echo " + OPTION)), [])

    def test_an_ordinary_node_helper(self):
        files = dict(helper(NODE_HELPER), **{"helper.js": "console.log('{}')\n"})
        for rule_id in ("B01", "B02", "B03", "B04", "B07", "B09", "B10", "B27"):
            self.assertEqual(self.got(rule_id, files), [], rule_id)
        held = self.result("B08", files).findings
        self.assertEqual([(f.severity, f.key) for f in held], [("hold", "helper:not-shell:helper.js")])
        self.assertEqual(held[0].as_dict()["confidence"], "low")

    def test_a_plain_shell_helper_is_followed(self):
        files = dict(helper(ROOT + "/helper.sh"), **{"helper.sh": "#!/bin/sh\necho '{}'\n"})
        for rule_id in ("B03", "B08", "B27"):
            self.assertEqual(self.got(rule_id, files), [], rule_id)

    def test_the_command_rules_read_it(self):
        launcher = helpers.NPX + " some-helper"
        for rule_id, command, severity in (("B03", "echo $(get-token)", "hold"), ("B04", ROOT + "/../x.sh", "block"),
                                           ("B09", launcher, "block"), ("B10", helpers.PIP_INSTALL + " x", "refused"),
                                           ("B24", CURL + PIPE, "warning")):
            found = self.result(rule_id, helper(command)).findings
            self.assertEqual([f.severity for f in found], [severity], rule_id)
            if rule_id != "B24":
                self.assertEqual(found[0].as_dict()["confidence"], "low", rule_id)

    def test_a_helper_that_is_not_text_leaves_the_checks_incomplete(self):
        for rule_id in ("B03", "B08", "B27", "B10"):
            self.assertEqual(self.status(rule_id, helper(["x"])), "not_checked", rule_id)
        for rule_id, expected in (("B02", "passed"), ("B07", "passed")):
            self.assertEqual(self.status(rule_id, helper(["x"])), expected, rule_id)


class MonitorTest(Case):
    def declared(self, command):
        """The same monitor in each place Claude Code reads one from."""
        entry = json.loads(monitors(command))
        yield {"monitors/monitors.json": monitors(command)}, helpers.good_manifest()
        yield {"config/m.json": monitors(command)}, helpers.good_manifest(
            experimental={"monitors": "./config/m.json"})
        yield {}, helpers.good_manifest(experimental={"monitors": entry})
        yield {}, helpers.good_manifest(monitors=entry)

    def test_every_place_is_read(self):
        for files, manifest in self.declared("echo " + OPTION):
            self.assertEqual(self.got("B27", files, manifest=manifest), [("block", "monitor:watch")], manifest)
        for files, manifest in self.declared(helpers.PIP_INSTALL + " x"):
            self.assertEqual([s for s, _ in self.got("B10", files, manifest=manifest)], ["refused"], manifest)

    def test_a_declared_value_replaces_the_default_file(self):
        files = {"monitors/monitors.json": monitors("echo " + OPTION), "config/m.json": monitors("echo ok")}
        manifest = helpers.good_manifest(experimental={"monitors": "./config/m.json"})
        self.assertEqual(self.got("B27", files, manifest=manifest), [])

    def test_a_monitor_command_with_a_variable_is_held_not_blocked(self):
        self.assertEqual([s for s, _ in self.got("B03", {"monitors/monitors.json": monitors("tail $LOG")})], ["hold"])

    def test_what_cannot_be_read_is_never_a_pass(self):
        bad = ({"monitors/monitors.json": "{ not json"}, {"monitors/monitors.json": "{}"},
               {"monitors/monitors.json": monitors(7)}, {"monitors/monitors.json": "[1]"})
        for files in bad:
            for rule_id in ("B03", "B27"):
                self.assertEqual(self.status(rule_id, files), "not_checked", files)
        for manifest in (helpers.good_manifest(experimental={"monitors": "./no.json"}),
                         helpers.good_manifest(experimental={"monitors": 7})):
            self.assertEqual(self.status("B27", manifest=manifest), "not_checked")
        self.assertEqual(engine.run(self.build(bad[0])).exit_code(), 4)


class NeverRunTest(Case):
    def test_commands_are_read_and_not_run(self):
        marker = os.path.join(self.tmp, "ran").replace("\\", "/")
        command = 'echo x > "%s"' % marker
        files = helper(command)
        files["monitors/monitors.json"] = monitors(command)
        files["hooks/hooks.json"] = json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command",
                                                                              "command": command}]}]}})
        engine.run(self.build(files))
        self.assertFalse(os.path.exists(marker))


class HookAndServerCommandsUnchangedTest(Case):
    def test_they_still_block_with_the_same_keys(self):
        files = {".mcp.json": servers(a={"command": "run", "args": ["$HOME"]})}
        self.assertEqual(self.got("B03", files), [("block", "variable:$HOME:run $HOME")])


class IndentedCodeTest(Case):
    def visible(self, text):
        return manifest_rules._count(manifest_rules.without_indented_code(text))

    def test_code_is_not_counted(self):
        for text in ("    %s\n", "Text\n\n    %s\n", "# Title\n    %s\n", "Text\n\n\t%s\n",
                     "- Item\n\n      %s\n", "- Item\n\nAfter the list.\n\n    %s\n", "Text\n---\n    %s\n",
                     "Text\n\n    first\n\n    %s\n"):
            self.assertLess(self.visible(text % WORDS), 45, repr(text))

    def test_prose_that_is_merely_indented_is_counted(self):
        for text in ("Text\n    %s\n", "- Item\n\n    %s\n", "- Item\n    %s\n", "1. Item\n\n   %s\n",
                     "- a\n    - b\n\n      %s\n", "- Item\n\n  Second.\n\n    %s\n", "- Item\nlazy line\n\n  %s\n",
                     "   %s\n"):
            self.assertGreaterEqual(self.visible(text % WORDS), 45, repr(text))

    def test_the_finding_says_why(self):
        self.assertEqual(self.got("L15", readme="# T\n\n    %s\n" % WORDS), [("block", "too-short-without-indented")])
        self.assertEqual(self.got("L15", readme="# T\n\n```\n%s\n```\n" % WORDS), [("block", "too-short")])
        self.assertEqual(self.got("L15", readme="# T\n\n- Item\n\n    %s\n" % WORDS), [])


class EffectTest(unittest.TestCase):
    def test_every_rule_is_named_and_none_falls_back_to_a_default(self):
        effects = {r["id"]: r["effect"] for r in api.list_rules()}
        self.assertEqual(set(effects), set(catalogue.EFFECT_OF))
        self.assertEqual({k for k, v in effects.items() if v == "runtime"}, {"B26", "B27", "L35", "L36"})
        self.assertEqual({k for k, v in effects.items() if v == "both"},
                         {"B04", "B05", "B18", "L03", "L21", "L25", "L26"})
        self.assertEqual({k for k, v in effects.items() if v == "house"}, {"L17", "L31", "L32"})


if __name__ == "__main__":
    unittest.main()
