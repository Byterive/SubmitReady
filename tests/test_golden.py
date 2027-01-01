"""The Markdown, text and JSON reports, compared with copies saved before Phase 1.

Set SUBMITREADY_UPDATE_GOLDEN=1 to write the copies again, and read the diff before committing it.
"""
import datetime
import io
import json
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from submitready.core import evidence

from tests import helpers
import preflight

GOLDEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden")
UPDATE = os.environ.get("SUBMITREADY_UPDATE_GOLDEN") == "1"
# The JSON keys that existed before Phase 1. "rules" is a count and changes when rules are added.
OLD_KEYS = ("files", "checked", "findings", "verdict")

HOOKS = json.dumps({"hooks": {"Stop": [{"hooks": [
    {"type": "command", "command": helpers.PLUGIN_ROOT + "/scripts/a.sh"}]}]}})
SERVERS = json.dumps({"mcpServers": {"local-notes": {"command": "node",
                                                     "args": [helpers.PLUGIN_ROOT + "/server.js"]}}})

CASES = {
    "clean": ({}, []),
    "blocking": ({"readme": None, "manifest": helpers.good_manifest(name="test"),
                  "files": {"bin/tool.txt": "x\n", ".DS_Store": "x"}}, []),
    "held": ({"manifest": helpers.good_manifest(name="test-plugin")}, []),
    "hooks": ({"files": {"hooks/hooks.json": HOOKS, "scripts/a.sh": "#!/bin/sh\necho ok\n",
                         ".mcp.json": SERVERS, "server.js": "console.log('ok')\n"}}, []),
    "verified": ({"files": {"hooks/hooks.json": HOOKS, "scripts/a.sh": "#!/bin/sh\necho ok\n"},
                  "readme": helpers.GOOD_README + "\nThe Stop hook runs a.sh.\n"}, ["--verified"]),
}


def report_for(root, fmt, extra):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = preflight.main([root, "--format", fmt] + extra)
    text = out.getvalue()
    for form in (root.replace("\\", "\\\\"), root):  # JSON escapes the backslashes
        text = text.replace(form, "<PLUGIN>")
    return code, text


class GoldenTest(helpers.PluginTest):
    def check(self, name, fmt):
        kwargs, extra = CASES[name]
        root = helpers.write_plugin(os.path.join(self.tmp, name + fmt), **kwargs)
        code, text = report_for(root, fmt, extra)
        path = os.path.join(GOLDEN, "%s.%s" % (name, fmt if fmt != "text" else "txt"))
        if UPDATE:
            os.makedirs(GOLDEN, exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        with open(path, encoding="utf-8") as fh:
            saved = fh.read()
        if fmt == "json":
            old, new = json.loads(saved), json.loads(text)
            # Findings gained keys in Phase 2; the saved ones must be unchanged, in the same order.
            new["findings"] = [{k: f[k] for k in old_f} for f, old_f in zip(new["findings"], old["findings"])] \
                if len(new["findings"]) == len(old["findings"]) else new["findings"]
            for key in OLD_KEYS:
                self.assertEqual(new[key], old[key], key)
            self.assertIsInstance(new["rules"], int)
            self.assertLessEqual(set(old), set(new))
        else:
            self.assertEqual(text, saved)
        return code

    # The day is fixed: later, sources fall due and the reports gain a "Stale evidence" section.
    @mock.patch.object(evidence, "today", lambda: datetime.date(2027, 1, 2))
    def test_reports_match_the_saved_copies(self):
        expected = {"clean": 0, "blocking": 2, "held": 1, "hooks": 2, "verified": 0}
        for name in CASES:
            for fmt in ("md", "text", "json"):
                with self.subTest(case=name, format=fmt):
                    self.assertEqual(self.check(name, fmt), expected[name])


if __name__ == "__main__":
    unittest.main()
