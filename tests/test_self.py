"""SubmitReady checks its own repository with its own rules."""
import os
import unittest

from tests import helpers


class SelfCheckTest(helpers.PluginTest):
    @unittest.skipUnless(helpers.has_git() and os.path.isdir(os.path.join(helpers.ROOT, ".git")),
                         "needs a Git checkout of submitready")
    def test_submitready_passes_its_own_check(self):
        res = self.run_rules(helpers.ROOT)
        serious = [(f.rule.id, f.severity, f.path, f.detail) for f in res.findings
                   if f.severity in ("stops", "block", "refused", "hold", "warning")]
        self.assertEqual(serious, [])


if __name__ == "__main__":
    unittest.main()
