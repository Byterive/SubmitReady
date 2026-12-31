"""SubmitReady checks its own repository with its own rules."""
import os
import unittest

from tests import helpers


class SelfCheckTest(helpers.PluginTest):
    @unittest.skipUnless(helpers.has_git() and os.path.isdir(os.path.join(helpers.ROOT, ".git")),
                         "needs a Git checkout of submitready")
    def test_submitready_passes_its_own_check(self):
        # SubmitReady ships Python scripts, so it has to be published by a Verified organization.
        res = self.run_rules(helpers.ROOT, verified=True)
        # L29 and L30 fire on the listing fields, which SubmitReady sets on purpose, and
        # B21 fires because a checker has to name what it checks.
        serious = [(f.rule.id, f.severity, f.path, f.detail) for f in res.findings
                   if f.severity in ("stops", "block", "refused", "hold", "warning")
                   and f.rule.id not in ("L29", "L30", "B21")]
        self.assertEqual(serious, [])


if __name__ == "__main__":
    unittest.main()
