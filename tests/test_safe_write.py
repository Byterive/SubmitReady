import os
import shutil
import tempfile
import unittest

from tests import helpers  # noqa: F401  (puts scripts/ on the path)
from submitready.core import safe_write
from submitready.core.safe_write import RefusedWrite


class SafeWriteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="submitready-sw-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def p(self, *parts):
        return os.path.join(self.tmp, *parts)

    def test_writes_new_file_atomically(self):
        safe_write.write_text(self.p("a.txt"), "hello")
        with open(self.p("a.txt"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "hello")
        self.assertEqual([n for n in os.listdir(self.tmp) if n.startswith(".tmp-")], [])

    def test_refuses_existing_file_unless_replace(self):
        safe_write.write_text(self.p("a.txt"), "one")
        with self.assertRaises(RefusedWrite):
            safe_write.write_text(self.p("a.txt"), "two")
        safe_write.write_text(self.p("a.txt"), "two", replace_ok=True)
        with open(self.p("a.txt"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "two")

    def test_refuses_input_file(self):
        safe_write.write_text(self.p("in.txt"), "data")
        with self.assertRaises(RefusedWrite):
            safe_write.write_text(self.p("in.txt"), "x", inputs=[self.p("in.txt")], replace_ok=True)

    @unittest.skipUnless(hasattr(os, "symlink"), "needs symbolic links")
    def test_refuses_symlink_target(self):
        safe_write.write_text(self.p("real.txt"), "keep")
        os.symlink(self.p("real.txt"), self.p("link.txt"))
        with self.assertRaises(RefusedWrite):
            safe_write.write_text(self.p("link.txt"), "x", replace_ok=True)
        with open(self.p("real.txt"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "keep")

    @unittest.skipUnless(hasattr(os, "link"), "needs hard links")
    def test_refuses_hard_link(self):
        safe_write.write_text(self.p("real.txt"), "keep")
        os.link(self.p("real.txt"), self.p("hard.txt"))
        with self.assertRaises(RefusedWrite):
            safe_write.write_text(self.p("hard.txt"), "x", replace_ok=True)
        with open(self.p("real.txt"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "keep")

    @unittest.skipUnless(hasattr(os, "symlink"), "needs symbolic links")
    def test_refuses_linked_folder_that_leads_out(self):
        os.mkdir(self.p("project"))
        os.mkdir(self.p("elsewhere"))
        os.symlink(self.p("elsewhere"), self.p("project", "via"))
        here = os.getcwd()
        os.chdir(self.p("project"))
        self.addCleanup(os.chdir, here)
        with self.assertRaises(RefusedWrite):
            safe_write.write_text(os.path.join("via", "a.txt"), "x")
        self.assertEqual(os.listdir(self.p("elsewhere")), [])

    @unittest.skipUnless(hasattr(os, "symlink"), "needs symbolic links")
    def test_links_above_the_current_folder_are_fine(self):
        os.mkdir(self.p("real"))
        os.symlink(self.p("real"), self.p("alias"))
        os.mkdir(self.p("work"))
        here = os.getcwd()
        os.chdir(self.p("work"))
        self.addCleanup(os.chdir, here)
        safe_write.write_text(self.p("alias", "a.txt"), "x")
        self.assertTrue(os.path.isfile(self.p("real", "a.txt")))

    def test_refuses_inside_read_only_folder(self):
        os.mkdir(self.p("plugin"))
        with self.assertRaises(RefusedWrite):
            safe_write.write_text(self.p("plugin", "report.md"), "x", read_only=[self.p("plugin")])
        with self.assertRaises(RefusedWrite):
            safe_write.make_new_folder(self.p("plugin", "copy"), read_only=[self.p("plugin")])

    def test_refuses_folder_target_and_missing_parent(self):
        os.mkdir(self.p("d"))
        with self.assertRaises(RefusedWrite):
            safe_write.write_text(self.p("d"), "x", replace_ok=True)
        with self.assertRaises(RefusedWrite):
            safe_write.write_text(self.p("missing", "a.txt"), "x")

    def test_make_new_folder(self):
        made = safe_write.make_new_folder(self.p("new"))
        self.assertTrue(os.path.isdir(made))
        with self.assertRaises(RefusedWrite):
            safe_write.make_new_folder(self.p("new"))
        safe_write.make_subfolders(made, "a/b")
        self.assertTrue(os.path.isdir(self.p("new", "a", "b")))
        with self.assertRaises(RefusedWrite):
            safe_write.make_subfolders(made, "../escape")

    def test_mode_is_kept(self):
        safe_write.write_bytes(self.p("run.sh"), b"#!/bin/sh\n", mode=0o755)
        if os.name == "posix":
            self.assertTrue(os.stat(self.p("run.sh")).st_mode & 0o100)


if __name__ == "__main__":
    unittest.main()
