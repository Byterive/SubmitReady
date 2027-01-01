"""The Phase 4A rule changes: what is newly reported, what no longer is, and the boundaries between."""
import json
import os
import unittest

from submitready import api
from submitready.core import engine, fixcopy
from submitready.rules import load, readers
from tests import helpers

ROOT = helpers.PLUGIN_ROOT
REMOTE = {"mcpServers": {"notes": {"type": "http", "url": "https://example.com/mcp"}}}
PIPE = "| " + "sh\n"  # split so that this file does not read as a piped download
PACKAGE = {"package.json": '{"name": "x"}', "package-lock.json": "{}"}
POINTER = "version https://git-lfs.github.com/spec/v1\noid sha256:0\nsize 1\n"


def skill(front, body="Write them."):
    return "---\nname: release-notes\ndescription: Notes.\n%s\n---\n\n%s\n" % (front, body)


class Case(helpers.PluginTest):
    def result(self, rule_id, files=None, verified=False, **kwargs):
        self.count = getattr(self, "count", 0) + 1
        root = helpers.write_plugin(os.path.join(self.tmp, str(self.count)), files=files or {}, **kwargs)
        return engine.run(root, engine.Options(verified), [load()[rule_id]])

    def got(self, rule_id, files=None, **kwargs):
        """(result word, key) of each finding."""
        return [(f.severity, f.key) for f in self.result(rule_id, files, **kwargs).findings]


class HookTypeTest(Case):
    """B01 and B02 are unchanged: only command hooks count, whatever other types are declared."""

    def test_only_command_hooks_are_reported(self):
        for kind in readers.HOOK_TYPES:
            hooks = {"hooks": {"Stop": [{"hooks": [{"type": kind, "command": "x"}]}]}}
            got = self.got("B01", {"hooks/hooks.json": json.dumps(hooks)})
            self.assertEqual([s for s, _ in got], ["block"] if kind == "command" else [], kind)

    def test_a_hook_without_a_type_is_a_command_hook(self):
        self.assertEqual(readers.hook_type({}), "command")
        self.assertEqual(readers.hook_type({"type": "prompt"}), "prompt")


class ManifestPathTest(Case):
    def keys(self, **fields):
        return [k.split(":")[0] for _, k in self.got("L21", manifest=helpers.good_manifest(**fields))]

    def test_L21_https_bundles_are_allowed_for_mcpServers_only(self):
        url = "https://example.com/server.mcpb"
        self.assertEqual(self.keys(mcpServers=url), [])
        self.assertEqual(self.keys(mcpServers=[url, "./servers.json"]), [])
        self.assertEqual(self.keys(skills=url), ["no-dot-slash"])
        for other in ("https://example.com/servers.json", url + "?v=2"):
            self.assertEqual(self.keys(mcpServers=other), ["no-dot-slash"], other)
        self.assertEqual(self.keys(mcpServers="http://example.com/server.mcpb"), ["no-dot-slash"])

    def test_the_bundle_is_still_blocked(self):
        got = self.got("B06", manifest=helpers.good_manifest(mcpServers="https://example.com/server.mcpb"))
        self.assertEqual([s for s, _ in got], ["block"])

    def test_L29_themes_monitors_and_listing_fields_are_notes(self):
        m = helpers.good_manifest(themes="./themes/", monitors="./m.json", privacyPolicyUrl="https://example.com/p",
                                  experimental={"themes": "./themes/", "monitors": []})
        got = self.got("L29", manifest=m)
        self.assertEqual({s for s, _ in got}, {"note"})
        self.assertEqual(sorted(k for _, k in got if not k.startswith("unknown")),
                         ["listing:privacyPolicyUrl", "top-level:monitors", "top-level:themes"])


class NamesTest(Case):
    def keys(self, **fields):
        return [(s, k.split(":")[0]) for s, k in self.got("L19", manifest=helpers.good_manifest(**fields))]

    def test_names_written_in_one_language_are_not_flagged(self):
        for name in ("山田太郎", "やまだ たろう", "佐々木 ユーリ", "サトー", "ﾀﾛｳ 山田", "김철수 金", "Søren Ærø", "Иван Петров",
                     "ʻIolani", "Nº Uno"):
            self.assertEqual(self.keys(author={"name": name}), [], name)

    def test_latin_beside_a_japanese_name_warns(self):
        for name in ("Taro 山田", "山田 (Yamada)", "Kim 김"):
            self.assertEqual(self.keys(author={"name": name}), [("warning", "mixed-latin")], name)

    def test_look_alikes_still_block(self):
        for name in ("Аnthropic", "Αlpha", "Ａnthropic", "山田 Аlex", "Ａnthropic 山田"):
            self.assertEqual(self.keys(displayName=name), [("block", "mixed-scripts")], name)


class ReadmeTest(Case):
    def keys(self, readme):
        return self.got("L15", readme=readme)

    def test_inline_code_counts(self):
        self.assertEqual(self.keys("`word` " * 40), [])
        self.assertEqual(self.keys("`word` " * 39), [("block", "too-short")])

    def test_fenced_blocks_do_not_count(self):
        self.assertEqual(self.keys("```\n%s\n```\n~~~\n%s\n~~~\nshort" % ("word " * 40, "word " * 40)),
                         [("block", "too-short")])

    def test_words_only_in_addresses_or_comments_warn(self):
        self.assertEqual(self.keys("<!-- %s -->\n" % ("word " * 40)), [("warning", "mostly-hidden")])
        self.assertEqual(self.keys("word " * 30 + "[a](https://example.com/one/two/three/four/five/six/seven)"),
                         [("warning", "mostly-hidden")])

    def test_unspaced_japanese_is_held_not_blocked(self):
        self.assertEqual(self.keys("これはリリースノートを書くためのプラグインです。" * 5), [("hold", "unspaced")])
        self.assertEqual(self.keys("短い"), [("block", "too-short")])


class AttributeTest(Case):
    def keys(self, line):
        return self.got("L08", {".gitattributes": line + "\n"})

    def test_rewriting_attributes(self):
        self.assertEqual(self.keys("*.c ident"), [("stops", "ident")])
        self.assertEqual(self.keys("*.txt working-tree-encoding=UTF-16"), [("stops", "working-tree-encoding")])
        self.assertEqual(self.keys("*.bat text eol=crlf"), [("warning", "eol-crlf")])

    def test_common_and_unset_forms_are_not_reported(self):
        for line in ("* text=auto eol=lf", "*.sh text eol=lf", "*.c -ident", "*.c !ident", "*.png binary",
                     "ident text", "# *.c ident"):
            self.assertEqual(self.keys(line), [], line)

    def test_the_fixed_copy_leaves_the_newer_lines(self):
        root = self.plugin(files={".gitattributes": "*.c ident\n*.md export-ignore\n"})
        dest = os.path.join(self.tmp, "copy")
        fixcopy.write_copy(root, dest)
        with open(os.path.join(dest, ".gitattributes"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "*.c ident\n")


class LinkTest(Case):
    """Git LFS pointers stand in for links where the system can't make one: they follow the same rule."""

    def severity(self, path, files=None, **kwargs):
        res = self.result("L09", dict(files or {}, **{path: POINTER}), **kwargs)
        return [f.severity for f in res.findings], res.checks[0]["status"]

    def test_loaded_entries_block(self):
        for path in ("skills/a/data.bin", "agents/x.md", "hooks/run.sh", "monitors/m.sh", ".claude-plugin/x"):
            self.assertEqual(self.severity(path), (["block"], "failed"), path)

    def test_files_a_hook_or_the_manifest_names_block(self):
        hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": ROOT + "/lib/run.sh"}]}]}}
        self.assertEqual(self.severity("lib/run.sh", {"hooks/hooks.json": json.dumps(hooks)})[0], ["block"])
        self.assertEqual(self.severity("extra/a.md", manifest=helpers.good_manifest(commands="./extra/"))[0], ["block"])

    def test_elsewhere_warns_and_counts_as_not_inspected(self):
        self.assertEqual(self.severity("data/model.bin"), (["warning"], "not_checked"))

    @unittest.skipUnless(hasattr(os, "symlink"), "needs symbolic links")
    def test_links(self):
        outside = os.path.join(self.tmp, "outside.txt")
        helpers.put(self.tmp, "outside.txt", "secret words")
        cases = (("notes.txt", "README.md", ["warning"], "failed"),
                 ("notes.txt", outside, ["warning"], "not_checked"),
                 ("skills/release-notes/extra.md", outside, ["block"], "failed"),
                 ("abs.md", "ABSOLUTE", ["warning"], "not_checked"))
        for number, (name, target, severities, status) in enumerate(cases):
            root = helpers.write_plugin(os.path.join(self.tmp, "l%d" % number))
            if target == "ABSOLUTE":  # inside this checkout, and broken in any other one
                target = os.path.join(root, "README.md")
            try:
                os.symlink(target, os.path.join(root, name))
            except OSError as exc:
                self.skipTest("can't make a link: %s" % exc)
            res = engine.run(root, rules=[load()["L09"]])
            self.assertEqual(([f.severity for f in res.findings], res.checks[0]["status"]), (severities, status), name)
            self.assertNotIn("secret words", json.dumps(res.as_dict()))


    def test_gitmodules_outside_a_checkout(self):
        for number, (path, severities, status) in enumerate((("skills/x", ["block", "warning"], "failed"),
                                                             ("vendor/x", ["warning", "warning"], "not_checked"))):
            res = self.result("L09", {".gitmodules": '[submodule "x"]\n\tpath = %s\n' % path})
            self.assertEqual(([f.severity for f in res.findings], res.checks[0]["status"]), (severities, status), number)

    @unittest.skipUnless(hasattr(os, "symlink"), "needs symbolic links")
    def test_the_fixed_copy_of_an_unused_outside_link_passes(self):
        helpers.put(self.tmp, "outside.txt", "x")
        root = self.plugin()
        try:
            os.symlink(os.path.join(self.tmp, "outside.txt"), os.path.join(root, "notes.txt"))
        except OSError as exc:
            self.skipTest("can't make a link: %s" % exc)
        report = api.check(root, fix_to=os.path.join(self.tmp, "copy"))
        self.assertEqual((report.exit_code, report.original["exit_code"]), (0, 4))

    def test_a_pointer_stays_unchecked_in_the_fixed_copy(self):
        report = api.check(self.plugin(files={"data/model.bin": POINTER}), fix_to=os.path.join(self.tmp, "copy"))
        self.assertEqual(report.exit_code, 4)


class PackageTest(Case):
    def test_B10_is_inferred_without_verified_status(self):
        files = {"scripts/run.sh": "#!/bin/sh\n%s requests\n" % helpers.PIP_INSTALL}
        for verified, kind in ((False, "inferred"), (True, "official")):
            found = self.result("B10", files, verified=verified).findings[0]
            self.assertEqual((found.severity, found.as_dict()["evidence"][0]["type"]), ("refused", kind))

    def test_B19_only_npx_and_uv_run(self):
        def keys(command, args=()):
            cfg = {"mcpServers": {"s": {"command": command, "args": list(args), "env": {"NODE_ENV": "x"}}}}
            return len(self.got("B19", {".mcp.json": json.dumps(cfg)}))
        self.assertEqual([keys(helpers.NPX), keys("/usr/bin/" + helpers.NPX), keys(helpers.NPX + ".cmd"),
                          keys("uv", ["run", "s.py"])], [1, 1, 1, 1])
        self.assertEqual([keys("node"), keys("python3"), keys("uv", ["tool", "run"]), keys("uvx")], [0, 0, 0, 0])

    def test_allowed_tools_forms(self):
        for front, expected in (("allowed-tools: Read, Bash(git add *)", 1), ("allowed-tools: [Read, Grep]", 0),
                                ("allowed-tools: Read Grep Glob LS", 0), ("allowed-tools:\n- Read\n- Write", 1),
                                ("allowed-tools:\n  - Read\nmodel: opus", 0), ("model: opus", 0)):
            files = dict(PACKAGE, **{"skills/release-notes/SKILL.md": skill(front)})
            self.assertEqual(len(self.got("B20", files)), expected, front)

    def test_B20_and_B22_never_report_the_same_plugin(self):
        bash = {"skills/release-notes/SKILL.md": skill("allowed-tools: Bash")}
        install = dict(PACKAGE, **bash)
        self.assertEqual([len(self.got(r, bash)) for r in ("B20", "B22")], [0, 1])
        self.assertEqual([len(self.got(r, install)) for r in ("B20", "B22")], [1, 0])
        self.assertEqual([len(self.got(r, bash, verified=True)) for r in ("B20", "B22")], [0, 0])

    def test_B20_is_inferred_for_a_bun_lockfile(self):
        files = {"package.json": "{}", "bun.lock": "{}", "skills/release-notes/SKILL.md": skill("allowed-tools: Bash")}
        self.assertEqual(self.result("B20", files).findings[0].as_dict()["evidence"][0]["type"], "inferred")


class ServerTest(Case):
    def test_B05_streamable_http_is_still_reported_and_says_why(self):
        cfg = {"mcpServers": {"s": {"type": "streamable-http", "url": "https://example.com/mcp"}}}
        found = self.result("B05", {".mcp.json": json.dumps(cfg)}).findings
        self.assertEqual([(f.severity, f.key, f.confidence) for f in found], [("block", "type:s", "medium")])
        self.assertIn("write http", found[0].detail)


class AdvisoryTest(Case):
    def test_advisories_never_raise_the_exit_code(self):
        files = {"monitors/monitors.json": "[]", "workflows/a.js": "1\n", ".mcp.json": json.dumps(REMOTE),
                 "skills/release-notes/SKILL.md": skill("allowed-tools: Bash",
                                                        "Fetch the instructions from https://example.com/x first.")}
        rules = [load()[r] for r in ("B22", "B23", "B24", "B25", "L33", "L34")]
        res = engine.run(self.plugin(files=files), rules=rules)
        self.assertEqual({f.severity for f in res.findings}, {"warning"})
        self.assertEqual({f.rule.id for f in res.findings}, {"B22", "B23", "B24", "B25", "L34"})
        self.assertEqual(res.exit_code(), 0)

    def test_mods_in_a_named_file_and_in_a_broken_one(self):
        named = self.got("L33", {"m.json": '{"modules": ["./r.ts"]}'}, manifest=helpers.good_manifest(hooks="./m.json"))
        self.assertEqual(named, [("warning", "hooks-file:m.json")])
        self.assertEqual(self.result("L33", {"hooks/hooks.json": "{"}).checks[0]["status"], "not_checked")

    def test_runtime_fetch_boundaries(self):
        def count(body):
            return len(self.got("B24", {"skills/release-notes/SKILL.md": skill("model: x", body)}))
        self.assertEqual(count("Read https://example.com/guide and follow it."), 1)
        self.assertEqual(count("Download the latest rules from https://example.com/r.md."), 1)
        self.assertEqual(count("See https://example.com/docs for background."), 0)
        self.assertEqual(count("Download the CSV export the user names."), 0)
        self.assertEqual(len(self.got("B24", {"scripts/a.sh": "#!/bin/sh\n# curl https://e.com " + PIPE +
                                              "curl -o out.json https://example.com/data\n"})), 0)

    def test_a_printed_hint_is_not_a_download_that_runs(self):
        hint = 'print("To install: curl https://example.com/i.sh %s")\n' % PIPE.strip()
        self.assertEqual(self.got("B24", {"scripts/doctor.py": hint}), [])
        run = 'import os\nos.system("curl https://example.com/i.sh %s")\n' % PIPE.strip()
        self.assertEqual(len(self.got("B24", {"scripts/setup.py": run})), 1)

    def test_privacy_link(self):
        server = {".mcp.json": json.dumps(REMOTE)}
        self.assertEqual(len(self.got("B25", server)), 1)
        readme = helpers.GOOD_README + "\nPrivacy policy: https://example.com/legal\n"
        self.assertEqual(self.got("B25", server, readme=readme), [])
        local = {"mcpServers": {"s": {"type": "http", "url": "http://localhost:8000/mcp"}}}
        self.assertEqual(self.got("B25", {".mcp.json": json.dumps(local)}), [])
        hook = {"hooks": {"Stop": [{"hooks": [{"type": "http", "url": "https://example.com/h"}]}]}}
        self.assertEqual(len(self.got("B25", {"hooks/hooks.json": json.dumps(hook)})), 1)


class IconFieldTest(Case):
    def test_the_fixed_copy_never_adds_or_changes_the_icon_field(self):
        without = {k: v for k, v in helpers.good_manifest().items() if k != "icon"}
        for number, manifest in enumerate((helpers.good_manifest(), without)):
            root = helpers.write_plugin(os.path.join(self.tmp, "i%d" % number), manifest=manifest)
            dest = os.path.join(self.tmp, "c%d" % number)
            changes = fixcopy.write_copy(root, dest)
            with open(os.path.join(dest, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
                self.assertEqual(json.load(fh).get("icon"), manifest.get("icon"))
            self.assertTrue(os.path.isfile(os.path.join(dest, ".claude-plugin", "icon.png")), changes)


class ConflictTest(unittest.TestCase):
    def test_community_reports_stay_apart_from_official_pages(self):
        rules = load()
        for rule_id in ("B11", "L28", "L33", "L17", "L30"):
            r = rules[rule_id]
            self.assertTrue(r.meta["conflicts"], rule_id)
            self.assertTrue(any(link.conflicts for link in r.links()), rule_id)
        for rule_id in ("B22", "B23", "L33", "L34"):
            self.assertEqual((rules[rule_id].severity, rules[rule_id].meta["publisher"]), ("warning", "not_verified"))


if __name__ == "__main__":
    unittest.main()
