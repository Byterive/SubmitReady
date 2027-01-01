import io
import json
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout

from tests import helpers
from submitready.core import engine
import preflight
from submitready.core import report

FAKE_SLACK = "xo" + "xb-" + "123456789012-abcdefghijkl"


def run_cli(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = preflight.main(list(args))
    return code, out.getvalue(), err.getvalue()


class ReportTest(helpers.PluginTest):
    def test_markdown_table_escapes_pipes_and_lists_sources(self):
        m = helpers.good_manifest(name="test")
        res = self.run_rules(self.plugin(manifest=m))
        # Windows can't create a file with "|" in its name, so add the finding directly.
        res.findings.append(engine.Finding(res.findings[0].rule, "warning", "docs/a|b.md", "x"))
        md = report.markdown(res, m)
        self.assertIn("| Result | Rule | Where | What we found | Fix |", md)
        self.assertIn("docs/a\\|b.md", md)
        self.assertIn("## Sources", md)
        self.assertIn("Not ready", md)

    def test_verdicts(self):
        root = self.plugin()
        res = self.run_rules(root)
        self.assertIn("Ready to validate", report.verdict(res))
        m = helpers.good_manifest(name="test-plugin")
        self.assertIn("reviewer", report.verdict(self.run_rules(self.plugin_in("held", manifest=m))))

    def plugin_in(self, sub, **kwargs):
        return helpers.write_plugin(os.path.join(self.tmp, sub), **kwargs)

    def test_no_format_shows_the_whole_credential(self):
        root = self.plugin(files={"docs/notes.md": "token %s\n" % FAKE_SLACK})
        res = self.run_rules(root)
        for fmt in report.FORMATS.values():
            self.assertNotIn(FAKE_SLACK, fmt(res, None))
        self.assertIn(FAKE_SLACK[:4], report.as_json(res))

    def test_json_report_parses(self):
        data = json.loads(report.as_json(self.run_rules(self.plugin())))
        self.assertEqual([f["rule"] for f in data["findings"]], ["L30", "L17"])
        self.assertEqual(data["checked"], engine.CHECKED)


class CliTest(helpers.PluginTest):
    def test_clean_plugin_exits_0(self):
        code, out, _ = run_cli(self.plugin(), "--format", "text")
        self.assertEqual(code, 0, out)

    def test_blocking_plugin_exits_2(self):
        code, out, _ = run_cli(self.plugin(readme=None))
        self.assertEqual(code, 2)
        self.assertIn("README missing", out)

    def test_repository_with_one_plugin_is_found(self):
        helpers.write_plugin(os.path.join(self.tmp, "repo", "plugins"))
        code, _, err = run_cli(os.path.join(self.tmp, "repo"))
        self.assertEqual(code, 0)
        self.assertIn("found the plugin", err)

    def test_marketplace_asks_to_pick_one(self):
        helpers.write_plugin(os.path.join(self.tmp, "m", "a"))
        helpers.write_plugin(os.path.join(self.tmp, "m", "b"))
        code, _, err = run_cli(os.path.join(self.tmp, "m"))
        self.assertEqual(code, 3)
        self.assertIn("Pick one plugin first", err)

    def test_report_file_is_never_written_inside_the_plugin(self):
        root = self.plugin()
        code, _, err = run_cli(root, "--out", os.path.join(root, "report.md"))
        self.assertEqual(code, 3)
        self.assertFalse(os.path.exists(os.path.join(root, "report.md")))

    def test_report_file_outside_and_replace(self):
        root = self.plugin()
        out = os.path.join(self.tmp, "report.json")
        self.assertEqual(run_cli(root, "--format", "json", "--out", out)[0], 0)
        self.assertEqual(run_cli(root, "--out", out)[0], 3)
        self.assertEqual(run_cli(root, "--out", out, "--replace")[0], 0)

    def test_list_rules(self):
        code, out, _ = run_cli("--list-rules")
        self.assertEqual(code, 0)
        self.assertIn("L01", out)

    def test_verified_flag(self):
        root = self.plugin(files={"hooks/hooks.json": json.dumps({"hooks": {"Stop": [{"hooks": [
            {"type": "command", "command": helpers.PLUGIN_ROOT + "/scripts/a.sh"}]}]}}), "scripts/a.sh": "#!/bin/sh\n"},
            readme=helpers.GOOD_README + "\nThe Stop hook runs a.sh.\n")
        self.assertEqual(run_cli(root)[0], 2)
        self.assertEqual(run_cli(root, "--verified")[0], 0)


if __name__ == "__main__":
    unittest.main()
