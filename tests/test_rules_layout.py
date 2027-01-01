import json
import os
import unittest

from tests import helpers


class CleanPluginTest(helpers.PluginTest):
    def test_a_clean_plugin_has_no_findings(self):
        root = self.plugin()
        # The portal warns about every icon field (L30), and the dummy icon sits in assets/ (L17 note).
        self.assertEqual([(f.rule.id, f.detail) for f in self.findings(root) if f.rule.id not in ("L17", "L30")], [])
        self.assertEqual(self.run_rules(root).exit_code(), 0)


class ManifestFileTest(helpers.PluginTest):
    def test_L01_no_manifest(self):
        root = self.plugin(manifest=None)
        self.assertRule(root, "L01", "block")

    def test_L02_broken_manifest(self):
        self.assertRule(self.plugin(manifest="{oops"), "L02", "block")


class FolderLayoutTest(helpers.PluginTest):
    def test_L03_top_level_bin(self):
        self.assertRule(self.plugin(files={"bin/tool.sh": "#!/bin/sh\n"}), "L03", "block")

    def test_L03_nested_bin_is_fine(self):
        self.assertNoRule(self.plugin(files={"scripts/bin/tool.sh": "#!/bin/sh\n"}), "L03")

    def test_L04_system_files(self):
        root = self.plugin(files={".DS_Store": b"\0\0\0\1Bud1", "docs/Thumbs.db": b"\0",
                                  "__MACOSX/x": "y"})
        self.assertRule(root, "L04", "block", count=3)

    def test_L05_bad_names(self):
        root = self.plugin(files={"docs/con.md": "x", "notes./a.md": "x"} if os.name != "nt" else {"docs/con2.md": "x"})
        if os.name != "nt":
            self.assertRule(root, "L05", "stops", count=2)

    @unittest.skipIf(os.path.normcase("A") == os.path.normcase("a"), "needs a case-sensitive file system")
    def test_L06_names_differ_only_by_capitals(self):
        root = self.plugin(files={"docs/Guide.md": "x", "docs/guide.md": "y"})
        self.assertRule(root, "L06", "stops")

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_L07_plugin_path_with_a_space(self):
        root = helpers.write_plugin(os.path.join(self.tmp, "repo", "my plugins"))
        helpers.git_init(os.path.join(self.tmp, "repo"))
        self.assertRule(root, "L07", "stops")

    def test_L08_gitattributes_inside(self):
        root = self.plugin(files={".gitattributes": "* text=auto\ntests/ export-ignore\n*.psd filter=lfs diff=lfs\n"})
        self.assertRule(root, "L08", "stops", count=2)

    def test_L08_plain_gitattributes_is_fine(self):
        self.assertNoRule(self.plugin(files={".gitattributes": "* text=auto eol=lf\n# export-ignore in a comment\n"}), "L08")

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_L08_gitattributes_at_repository_root(self):
        repo = os.path.join(self.tmp, "repo")
        root = helpers.write_plugin(os.path.join(repo, "plugins"))
        helpers.put(repo, ".gitattributes", "*.bin filter=lfs\n")
        helpers.git_init(repo)
        self.assertRule(root, "L08", "stops", contains="filter")

    def test_L09_link(self):
        if not hasattr(os, "symlink"):
            self.skipTest("needs symbolic links")
        root = self.plugin()
        os.symlink(os.path.join(root, "README.md"), os.path.join(root, "README-link.md"))
        self.assertRule(root, "L09", "warning", contains="symbolic link")

    def test_L09_lfs_pointer(self):
        pointer = "version https://git-lfs.github.com/spec/v1\noid sha256:%s\nsize 123\n" % ("a" * 64)
        self.assertRule(self.plugin(files={"assets/big.psd": pointer}), "L09", contains="LFS")

    def test_L10_file_over_5_mib(self):
        self.assertRule(self.plugin(files={"data/big.txt": "a" * (5 * 1024 * 1024)}), "L10", "stops")

    def test_L12_text_over_256_kib(self):
        root = self.plugin(files={"docs/long.md": "word " * 60000})
        self.assertRule(root, "L12", "hold")

    def test_L12_images_may_be_large(self):
        big = helpers.png(64, 64) + b""
        root = self.plugin(files={"assets/photo.png": big})
        self.assertNoRule(root, "L12")

    def test_L13_too_many_files(self):
        root = self.plugin(files={"docs/n%03d.md" % i: "x" for i in range(515)})
        self.assertRule(root, "L13", "hold")

    def test_L14_binary_and_broken_image(self):
        root = self.plugin(files={"docs/manual.pdf": b"%PDF-1.4\0\0\0", "assets/cut.png": helpers.png(8, 8)[:40],
                                  "fonts/x.ttf": b"\0\1\0\0"})
        found = self.assertRule(root, "L14", "hold", count=2)
        self.assertTrue(any("not a whole PNG" in f.detail for f in found))


class ReadmeLicenceTest(helpers.PluginTest):
    def test_L15_missing_readme(self):
        self.assertRule(self.plugin(readme=None), "L15", "block", contains="missing")

    def test_L15_short_readme_with_code(self):
        readme = "Short words only.\n\n```\n" + "code " * 100 + "\n```\n"
        self.assertRule(self.plugin(readme=readme), "L15", "block", contains="words")

    def test_L16_no_licence(self):
        m = helpers.good_manifest()
        del m["license"]
        self.assertRule(self.plugin(manifest=m, licence=False), "L16", "block")

    def test_L16_licence_field_is_enough(self):
        self.assertNoRule(self.plugin(licence=False), "L16")


class IconTest(helpers.PluginTest):
    def test_L17_no_icon_field(self):
        m = helpers.good_manifest()
        del m["icon"]
        self.assertRule(self.plugin(manifest=m), "L17", "warning", contains="no icon")

    def test_L17_icon_missing_file(self):
        self.assertRule(self.plugin(icon=False), "L17", "block", contains="not in the plugin")

    def test_L17_icon_climbs_out(self):
        self.assertRule(self.plugin(manifest=helpers.good_manifest(icon="../icon.png")), "L17", "block")

    def test_L17_icon_without_dot_slash(self):
        self.assertRule(self.plugin(manifest=helpers.good_manifest(icon="assets/icon.png")), "L17", "block")

    def test_L17_icon_not_square(self):
        root = self.plugin(icon=False, files={"assets/icon.png": helpers.png(64, 32)})
        self.assertRule(root, "L17", "warning", contains="64 by 32")


class NameTest(helpers.PluginTest):
    def check(self, name):
        return self.findings(self.plugin(manifest=helpers.good_manifest(name=name)), "L18")

    def test_reserved_whole_names(self):
        for name in ("claude", "plugin", "mcp", "test", "official"):
            with self.subTest(name=name):
                self.assertEqual([f.severity for f in self.check(name)], ["block"])
                helpers.shutil.rmtree(os.path.join(self.tmp, "plugin"))

    def test_reserved_prefix_and_official(self):
        self.assertEqual(self.check("claude-tools")[0].severity, "block")
        helpers.shutil.rmtree(os.path.join(self.tmp, "plugin"))
        self.assertEqual(self.check("official-anthropic-kit")[0].severity, "block")

    def test_non_ascii_name_blocks(self):
        self.assertIn("Non-ASCII", self.check("caf\u00e9-tools")[0].detail)

    def test_uppercase_is_a_warning(self):
        self.assertEqual([f.severity for f in self.check("MyTool")], ["warning"])

    def test_claude_as_a_word_is_a_warning(self):
        self.assertEqual([f.severity for f in self.check("notes-for-claude")], ["warning"])

    def test_generic_name_is_held(self):
        self.assertEqual([f.severity for f in self.check("test-plugin")], ["hold"])

    def test_own_name_is_fine(self):
        self.assertEqual(self.check("submitready"), [])


class ManifestFieldTest(helpers.PluginTest):
    def test_L19_mixed_scripts_and_invisible_characters(self):
        m = helpers.good_manifest(displayName="P\u0430yPal Tools", author={"name": "Byte\u200brive"})
        found = self.assertRule(self.plugin(manifest=m), "L19", "block", count=2)
        self.assertTrue(any("CYRILLIC" in f.detail for f in found))

    def test_L19_one_script_is_fine(self):
        m = helpers.good_manifest(displayName="\u0645\u0644\u062d\u0642")
        self.assertNoRule(self.plugin(manifest=m), "L19")

    def test_L20_misspelled_and_experimental_keys(self):
        m = helpers.good_manifest(mcp_servers={}, experimental={"hooks": "./h.json"})
        self.assertRule(self.plugin(manifest=m), "L20", "block", count=2)

    def test_L21_component_paths(self):
        m = helpers.good_manifest(skills="../shared", commands=["./ok", "/abs/cmds"], agents="agents/x.md")
        self.assertRule(self.plugin(manifest=m), "L21", "block", count=3)

    def test_L22_missing_basics(self):
        m = helpers.good_manifest()
        for key in ("description", "version", "author"):
            del m[key]
        self.assertRule(self.plugin(manifest=m), "L22", "warning", count=3)

    def test_L23_http_links(self):
        m = helpers.good_manifest(homepage="http://example.com", supportUrl="https://example.com")
        self.assertRule(self.plugin(manifest=m), "L23", "warning", count=1)

    def test_L24_image_in_code(self):
        readme = helpers.GOOD_README + "\n![icon](assets/icon.png)\n\nRun `open assets/icon.png`.\n"
        root = self.plugin(readme=readme)
        self.assertRule(root, "L24", "refused", count=1)
        self.assertRule(root, "L24", "hold", verified=True)

    def test_L24_markdown_image_is_fine(self):
        self.assertNoRule(self.plugin(readme=helpers.GOOD_README + "\n![icon](assets/icon.png)\n"), "L24")

    def test_L25_front_matter(self):
        root = self.plugin(files={
            "skills/a/SKILL.md": "---\nname: a\ndescription: fine\n",
            "skills/b/SKILL.md": "---\nname: b\ndescription:\n  - one\n---\n",
            "skills/c/SKILL.md": "No front matter.\n",
            "commands/d.md": "---\nname d\n---\n",
        })
        self.assertRule(root, "L25", "block", count=3)
        self.assertRule(root, "L25", "warning", contains="no front matter")

    def test_L25_name_folder_mismatch(self):
        root = self.plugin(files={"skills/e/SKILL.md": "---\nname: other\ndescription: x\n---\n"})
        self.assertRule(root, "L25", "warning", contains="does not match")

    @unittest.skipIf(os.path.normcase("A") == os.path.normcase("a"), "needs a case-sensitive file system")
    def test_L26_component_spelling(self):
        root = self.plugin(skill=False, files={"Skills/x/SKILL.md": helpers.GOOD_SKILL,
                                               "skills/y/skill.md": helpers.GOOD_SKILL,
                                               "hooks/Hooks.json": "{}"})
        self.assertRule(root, "L26", "block", count=3)

    def test_L27_hooks_json_named(self):
        root = self.plugin(manifest=helpers.good_manifest(hooks="./hooks/hooks.json"),
                           files={"hooks/hooks.json": json.dumps({"hooks": {}})})
        self.assertRule(root, "L27", "warning")


class RepositorySizeTest(helpers.PluginTest):
    def test_L11_small_repository_is_fine(self):
        self.assertNoRule(self.plugin(), "L11")


if __name__ == "__main__":
    unittest.main()
