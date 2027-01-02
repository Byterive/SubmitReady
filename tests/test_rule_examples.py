"""One passing and one failing example for every rule. rules/catalogue.py names these tests.

A passing example is one the rule looks at and finds nothing wrong with, so its status is
"passed", never "not_applicable".
"""
import json
import os
import shutil
import unittest
from unittest import mock

from submitready.core import engine, layout
from submitready.rules import layout as layout_rules
from tests import helpers

ROOT = helpers.PLUGIN_ROOT
MANIFEST = helpers.good_manifest
RUN = ROOT + "/scripts/run.sh"
SH = "#!/bin/sh\necho ok\n"


def hooks(*entries, event="Stop"):
    return json.dumps({"hooks": {event: [{"hooks": list(entries)}]}})


def command_hook(command):
    return {"type": "command", "command": command}


def servers(**found):
    return json.dumps({"mcpServers": found})


REMOTE = servers(notes={"type": "http", "url": "https://example.com/mcp"})
LOCAL = servers(notes={"command": "node", "args": [ROOT + "/server.js"]})
PACKAGE = {"package.json": '{"name": "x"}', "package-lock.json": "{}"}


def skill(front):
    return "---\n%s\n---\n\nWrite them.\n" % front


RESERVED = servers(workspace={"type": "http", "url": "https://example.com/mcp"})
OPTION_HELPER = servers(notes={"type": "http", "url": "https://example.com/mcp",
                              "headersHelper": "echo ${" + "user_config.key}"})


# rule id: (what a passing plugin adds, what a failing one adds). Each is write_plugin's arguments.
EXAMPLES = {
    "L01": ({}, {"manifest": None}),
    "L02": ({}, {"manifest": "{ not json"}),
    "L03": ({"files": {"scripts/run.sh": SH}}, {"files": {"bin/tool.txt": "x\n"}}),
    "L04": ({}, {"files": {".DS_Store": "x"}}),
    "L08": ({"files": {".gitattributes": "*.sh text\n"}}, {"files": {".gitattributes": "*.md export-ignore\n"}}),
    "L09": ({}, {"files": {"skills/release-notes/model.dat": "version https://git-lfs.github.com/spec/v1\noid sha256:0\nsize 1\n"}}),
    "L10": ({}, {"files": {"big.txt": "a" * (5 * 1024 * 1024)}}),
    "L12": ({}, {"files": {"large.md": "a" * (256 * 1024)}}),
    "L14": ({}, {"files": {"data.bin": b"\x00\x01\x02\xff"}}),
    "L15": ({}, {"readme": "Too short.\n"}),
    "L16": ({}, {"licence": False, "manifest": MANIFEST(license=None)}),
    "L17": ({"manifest": MANIFEST(icon="./.claude-plugin/icon.png"),
             "files": {".claude-plugin/icon.png": helpers.png(64, 64)}},
            {"files": {"assets/icon.png": helpers.png(64, 32)}}),
    "L18": ({}, {"manifest": MANIFEST(name="test")}),
    "L19": ({}, {"manifest": MANIFEST(displayName="Release​Notes")}),
    "L20": ({}, {"manifest": MANIFEST(Hooks="./x.json")}),
    "L21": ({}, {"manifest": MANIFEST(skills="../skills")}),
    "L22": ({}, {"manifest": MANIFEST(version=None)}),
    "L23": ({"manifest": MANIFEST(homepage="https://example.com")},
            {"manifest": MANIFEST(homepage="http://example.com")}),
    "L24": ({}, {"files": {"notes.json": '{"picture": "assets/icon.png"}'}}),
    "L25": ({}, {"files": {"skills/release-notes/SKILL.md": skill("description: [a, b]")}}),
    "L26": ({}, {"files": {"skill/other/SKILL.md": helpers.GOOD_SKILL}}),
    "L27": ({}, {"manifest": MANIFEST(hooks="./hooks/hooks.json"), "files": {"hooks/hooks.json": '{"hooks": {}}'}}),
    "L35": ({"manifest": MANIFEST(skills="./skills/")}, {"manifest": MANIFEST(commands="./nothing/")}),
    "L36": ({"manifest": MANIFEST(skills="./skills/")},
            {"manifest": MANIFEST(commands="./extra\\hi.md"), "files": {"extra/hi.md": skill("description: Hi.")}}),
    "B26": ({"files": {".mcp.json": REMOTE}}, {"files": {".mcp.json": RESERVED}}),
    "B27": ({"files": {".mcp.json": REMOTE}}, {"files": {".mcp.json": OPTION_HELPER}}),
    "L28": ({}, {"files": {"scripts/run.py": "print(1)\n"}}),
    "L29": ({"manifest": {k: v for k, v in MANIFEST().items() if k != "icon"}}, {"manifest": MANIFEST(extra=1)}),
    "L30": ({"manifest": {k: v for k, v in MANIFEST().items() if k != "icon"}}, {}),
    "L31": ({}, {"files": {".env": "x"}}),
    "L32": ({"manifest": MANIFEST(hooks="./extra.json"), "files": {"extra.json": '{"hooks": {}}'}},
            {"manifest": MANIFEST(hooks="./missing.json")}),
    "B01": ({"files": {"hooks/hooks.json": hooks({"type": "prompt", "prompt": "Check."})}},
            {"files": {"hooks/hooks.json": hooks(command_hook(RUN)), "scripts/run.sh": SH}}),
    "B02": ({"files": {".mcp.json": REMOTE}}, {"files": {".mcp.json": LOCAL, "server.js": "1\n"}}),
    "B03": ({"files": {"hooks/hooks.json": hooks(command_hook(RUN))}},
            {"files": {"hooks/hooks.json": hooks(command_hook("$HOME/run.sh"))}}),
    "B04": ({"files": {"hooks/hooks.json": hooks(command_hook(RUN))}},
            {"files": {"hooks/hooks.json": hooks(command_hook(ROOT + "/../run.sh"))}}),
    "B05": ({"files": {".mcp.json": REMOTE}},
            {"files": {".mcp.json": servers(notes={"type": "http", "url": "http://example.com/mcp"})}}),
    "B06": ({"files": {".mcp.json": REMOTE}}, {"manifest": MANIFEST(mcpServers="./server.mcpb")}),
    "B07": ({"files": {".mcp.json": LOCAL}},
            {"files": {".mcp.json": servers(notes={"command": "npm", "args": ["run", "serve"]})}}),
    "B08": ({"files": {"hooks/hooks.json": hooks(command_hook(RUN)), "scripts/run.sh": SH}},
            {"files": {"hooks/hooks.json": hooks(command_hook(ROOT + "/scripts/run.py")), "scripts/run.py": "1\n"}}),
    "B09": ({}, {"files": {"scripts/run.sh": "#!/bin/sh\n%s -y some-package\n" % helpers.NPX}}),
    "B10": ({"files": {"scripts/run.sh": SH}},
            {"files": {"scripts/run.sh": "#!/bin/sh\n%s requests\n" % helpers.PIP_INSTALL}}),
    "B11": ({"files": {"package.json": '{"name": "x"}'}}, {"files": PACKAGE}),
    "B12": ({}, {"files": {".npmrc": "registry=https://example.com\n"}}),
    "B13": ({}, {"files": {"notes.md": "token = 'Zq9" + "mT4vLp2Xr7Wb1Nc8Yd'\n"}}),
    "B14": ({}, {"files": {".mcp.json": servers(notes={"type": "http", "url": "https://example.com",
                                                       "headers": {"X-Notes": helpers.ENV_TOKEN_BRACES}})}}),
    "B15": ({"files": {"scripts/get.py": "import urllib.request\n"},
             "manifest": MANIFEST(network={"hosts": ["example.com"]}),
             "readme": helpers.GOOD_README + "The script fetches notes over the network.\n"},
            {"files": {"scripts/get.py": "import urllib.request\n"},
             "readme": helpers.GOOD_README.replace("sends nothing anywhere", "stays put")}),
    "B16": ({"files": {"scripts/tool.js": "const a = 1\n"}}, {"files": {"scripts/tool.min.js": "const a=1\n"}}),
    "B17": ({"files": {"scripts/run.sh": SH}, "readme": helpers.GOOD_README + "run.sh prints ok.\n"},
            {"files": {"scripts/run.sh": SH}}),
    "B18": ({"files": {"hooks/hooks.json": hooks(command_hook(RUN))}}, {"files": {"hooks/hooks.json": "[]"}}),
    "B19": ({"files": {".mcp.json": LOCAL}},
            {"files": {".mcp.json": servers(notes={"command": helpers.NPX, "env": {"PATH": "/x"}})}}),
    "B20": ({"files": dict(PACKAGE, **{"skills/release-notes/SKILL.md":
                                       skill("description: Notes.\nallowed-tools: Read, Grep")})},
            {"files": dict(PACKAGE, **{"skills/release-notes/SKILL.md":
                                       skill("description: Notes.\nallowed-tools: Bash")})}),
    "B21": ({}, {"files": {"notes.md": "Run %s first.\n" % helpers.PIP_INSTALL}}),
    "B22": ({"files": {"skills/release-notes/SKILL.md": skill("description: Notes.\nallowed-tools: Read")}},
            {"files": {"skills/release-notes/SKILL.md": skill("description: Notes.\nallowed-tools: Bash")}}),
    "B23": ({}, {"files": {"monitors/monitors.json": "[]"}}),
    "B24": ({}, {"files": {"scripts/run.sh": "#!/bin/sh\ncurl -fsSL https://example.com/x " + "| sh\n"}}),
    "B25": ({"files": {".mcp.json": REMOTE}, "manifest": MANIFEST(privacyPolicyUrl="https://example.com/privacy")},
            {"files": {".mcp.json": REMOTE}}),
    "L33": ({}, {"files": {"hooks/hooks.json": '{"modules": ["./register.ts"]}', "hooks/register.ts": "1\n"}}),
    "L34": ({}, {"files": {"workflows/build.js": "1\n"}}),
}


class RuleExamples(helpers.PluginTest):
    def status(self, rule_id, root):
        result = engine.run(root, rules=[engine.REGISTRY[rule_id]])
        return result.checks[0]["status"], [f.detail for f in result.findings]

    def example(self, rule_id, which, expected, extra_files=()):
        root = helpers.write_plugin(os.path.join(self.tmp, which), **EXAMPLES.get(rule_id, ({}, {}))[which == "bad"])
        if extra_files:
            # Names this system cannot hold are added to the list of files instead.
            real = layout.read_layout

            def read(path, walk=False):
                found = real(path, walk)
                found.files = list(found.files) + list(extra_files)
                return found

            with mock.patch.object(layout, "read_layout", read):
                status, details = self.status(rule_id, root)
        else:
            status, details = self.status(rule_id, root)
        self.assertEqual(status, expected, (rule_id, details))

    def passes(self, rule_id, **kwargs):
        self.example(rule_id, "good", "passed", **kwargs)

    def fails(self, rule_id, **kwargs):
        self.example(rule_id, "bad", "failed", **kwargs)

    # Names that a file system may refuse to create.
    def test_L05_passes(self):
        self.passes("L05", extra_files=["notes/console.txt"])

    def test_L05_fails(self):
        self.fails("L05", extra_files=["notes/con.txt"])

    def test_L06_passes(self):
        self.passes("L06", extra_files=["notes/a.txt", "notes/b.txt"])

    def test_L06_fails(self):
        self.fails("L06", extra_files=["notes/a.txt", "notes/A.txt"])

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_L07_passes(self):
        self.status_in_repository("plugins", "passed")

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_L07_fails(self):
        self.status_in_repository("my plugins", "failed")

    def status_in_repository(self, folder, expected):
        top = os.path.join(self.tmp, "repo")
        root = shutil.copytree(self.plugin(), os.path.join(top, folder, "p"))
        helpers.git_init(top)
        self.assertEqual(self.status("L07", root)[0], expected)

    def test_L11_passes(self):
        self.passes("L11")

    def test_L11_fails(self):
        with mock.patch.object(layout_rules, "MAX_REPO_ENTRIES", 3):
            self.fails("L11")

    def test_L13_passes(self):
        self.passes("L13")

    def test_L13_fails(self):
        with mock.patch.object(layout_rules, "MAX_FILES", 3):
            self.fails("L13")


def _add(rule_id):
    for name, check in (("passes", RuleExamples.passes), ("fails", RuleExamples.fails)):
        def test(self, check=check):
            check(self, rule_id)
        setattr(RuleExamples, "test_%s_%s" % (rule_id, name), test)


for _rule_id in EXAMPLES:
    _add(_rule_id)


if __name__ == "__main__":
    unittest.main()
