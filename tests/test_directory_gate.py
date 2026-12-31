"""Run the directory gate copied from game-craft-2d on this repository.

This is a stopgap: once SubmitReady's own rules exist, the repository checks
itself with them and this file goes away.
"""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class DirectoryGateTest(unittest.TestCase):
    def test_no_block_or_hold(self):
        res = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tests", "directory_check.py"), ROOT],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.assertEqual(res.returncode, 0, res.stdout)


if __name__ == "__main__":
    unittest.main()
