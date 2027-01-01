"""The integration examples, run for real against a single-file build."""
import os
import shutil
import subprocess
import sys
import unittest

from tests import helpers

EXAMPLES = os.path.join(helpers.ROOT, "examples")


class ExampleTest(helpers.PluginTest):
    def setUp(self):
        super().setUp()
        self.pyz = os.path.join(self.tmp, "submitready.pyz")
        subprocess.run([sys.executable, os.path.join(helpers.SCRIPTS, "build_pyz.py"), self.pyz], check=True,
                       capture_output=True)
        self.good = helpers.write_plugin(os.path.join(self.tmp, "good"))
        self.bad = helpers.write_plugin(os.path.join(self.tmp, "bad"), files={".DS_Store": "x"})

    def run_example(self, program, name, *args, **env):
        full = dict(os.environ, SUBMITREADY_PYZ=self.pyz, PYTHON=sys.executable.replace("\\", "/"), **env)
        return subprocess.run([program, os.path.join(EXAMPLES, name)] + list(args), capture_output=True, text=True,
                              env=full, cwd=self.tmp, timeout=120)

    def check_both(self, program, name, **env):
        good, bad = (self.run_example(program, name, root, **env) for root in (self.good, self.bad))
        self.assertEqual((good.returncode, bad.returncode), (0, 2), good.stderr + bad.stderr)
        self.assertIn(".DS_Store", bad.stdout)

    def test_python(self):
        self.check_both(sys.executable, "check_plugin.py", PYTHONPATH=helpers.ROOT)

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_node(self):
        self.check_both(shutil.which("node"), "check_plugin.js")

    @unittest.skipUnless(os.name != "nt" and shutil.which("sh"), "needs a POSIX shell")
    def test_shell(self):
        self.check_both(shutil.which("sh"), "check_plugin.sh")

    def test_the_outside_project_loop_ends_with_a_pass(self):
        p = self.run_example(sys.executable, "fix_loop.py")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("round 1: blocked, exit 2", p.stdout)
        self.assertIn("passed, exit 0", p.stdout)


if __name__ == "__main__":
    unittest.main()
