import os
import subprocess
import unittest

from tests import helpers
from submitready.core import layout


class LayoutTest(helpers.PluginTest):
    def test_finds_one_plugin_in_a_repository(self):
        root = self.plugin()
        self.assertEqual(layout.find_plugins(self.tmp), [root])

    def test_finds_every_plugin_in_a_marketplace(self):
        a = helpers.write_plugin(os.path.join(self.tmp, "a"))
        b = helpers.write_plugin(os.path.join(self.tmp, "b"))
        self.assertEqual(sorted(layout.find_plugins(self.tmp)), sorted([a, b]))

    def test_walk_lists_files_and_links_without_following(self):
        root = self.plugin()
        if not hasattr(os, "symlink"):
            self.skipTest("needs symbolic links")
        outside = os.path.join(self.tmp, "outside")
        os.mkdir(outside)
        helpers.put(outside, "secret.txt", "do not read")
        os.symlink(outside, os.path.join(root, "linked"))
        lay = layout.read_layout(root)
        self.assertIn("linked", lay.files)
        self.assertIn("linked", lay.links)
        self.assertNotIn("linked/secret.txt", lay.files)
        self.assertIsNone(layout.read_bytes(root, "linked/secret.txt"))
        self.assertIsNone(layout.read_bytes(root, "linked"))

    def test_read_bytes_refuses_file_link_out_of_the_folder(self):
        root = self.plugin()
        if not hasattr(os, "symlink"):
            self.skipTest("needs symbolic links")
        outside = helpers.put(self.tmp, "outside.txt", "secret")
        os.symlink(outside, os.path.join(root, "notes.txt"))
        self.assertIsNone(layout.read_bytes(root, "notes.txt"))
        self.assertIsNotNone(layout.read_bytes(root, "README.md"))

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_git_listing_leaves_out_ignored_files_and_finds_submodules(self):
        root = self.plugin(files={".gitignore": "build/\n", "build/out.bin": b"\0\1"})
        helpers.git_init(root)
        sha = subprocess.run(["git", "-C", root, "hash-object", "-w", "README.md"], stdout=subprocess.PIPE,
                             check=True).stdout.decode().strip()
        subprocess.run(["git", "-C", root, "update-index", "--add", "--cacheinfo", "160000,%s,vendor/lib" % sha],
                       check=True)
        lay = layout.read_layout(root)
        self.assertTrue(lay.from_git)
        self.assertNotIn("build/out.bin", lay.files)
        self.assertIn("README.md", lay.files)
        self.assertEqual(lay.submodules, ["vendor/lib"])

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_plugin_in_a_subfolder_lists_paths_from_the_plugin(self):
        root = helpers.write_plugin(os.path.join(self.tmp, "repo", "plugins"))
        helpers.git_init(os.path.join(self.tmp, "repo"))
        lay = layout.read_layout(root)
        self.assertIn(".claude-plugin/plugin.json", lay.files)
        self.assertEqual(os.path.realpath(lay.repo_root), os.path.realpath(os.path.join(self.tmp, "repo")))


if __name__ == "__main__":
    unittest.main()
