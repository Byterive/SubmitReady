import unittest

from tests import helpers
from submitready.core import engine


def make_rule(rule_id, severity, items):
    return engine.Rule(rule_id, "title " + rule_id, severity, "https://example.invalid/" + rule_id,
                       "fix " + rule_id, lambda ctx: iter(items))


class EngineTest(helpers.PluginTest):
    def test_findings_are_sorted_most_serious_first(self):
        root = self.plugin()
        rules = [make_rule("Z1", "warning", ["w"]), make_rule("A1", "hold", ["h"]),
                 make_rule("M1", "block", [("b", "x.md")]), make_rule("N1", "stops", ["s"])]
        res = engine.run(root, rules=rules)
        self.assertEqual([f.severity for f in res.findings], ["stops", "block", "hold", "warning"])
        self.assertEqual(res.findings[1].path, "x.md")
        self.assertEqual(res.exit_code(), 2)

    def test_a_finding_can_change_its_result(self):
        root = self.plugin()
        res = engine.run(root, rules=[make_rule("A1", "block", [("softer", None, "note")])])
        self.assertEqual(res.findings[0].severity, "note")
        self.assertEqual(res.exit_code(), 0)

    def test_exit_codes(self):
        root = self.plugin()
        self.assertEqual(engine.run(root, rules=[]).exit_code(), 0)
        self.assertEqual(engine.run(root, rules=[make_rule("A", "hold", ["x"])]).exit_code(), 1)
        self.assertEqual(engine.run(root, rules=[make_rule("A", "refused", ["x"])]).exit_code(), 2)

    def test_duplicate_findings_are_dropped(self):
        root = self.plugin()
        res = engine.run(root, rules=[make_rule("A", "warning", ["same", "same"])])
        self.assertEqual(len(res.findings), 1)

    def test_unknown_result_is_refused(self):
        with self.assertRaises(ValueError):
            make_rule("A", "fatal", [])
        root = self.plugin()
        with self.assertRaises(ValueError):
            engine.run(root, rules=[make_rule("A", "block", [("x", None, "fatal")])])

    def test_registering_the_same_id_twice_fails(self):
        engine.rule("T-dup", "t", "note", "s", "f")(lambda ctx: [])
        try:
            with self.assertRaises(ValueError):
                engine.rule("T-dup", "t", "note", "s", "f")(lambda ctx: [])
        finally:
            del engine.REGISTRY["T-dup"]

    def test_a_rule_that_crashes_becomes_a_warning(self):
        root = self.plugin()

        def broken(ctx):
            raise KeyError("odd")
            yield "never"
        bad = engine.Rule("X1", "broken", "block", "s", "f", broken)
        res = engine.run(root, rules=[bad, make_rule("Y1", "note", ["fine"])])
        self.assertEqual([f.rule.id for f in res.findings], ["X1", "Y1"])
        self.assertEqual(res.findings[0].severity, "warning")
        self.assertIn("could not finish", res.findings[0].detail)

    def test_every_finding_carries_its_source_and_date(self):
        root = self.plugin()
        res = engine.run(root, rules=[make_rule("A", "warning", ["x"])])
        d = res.as_dict()["findings"][0]
        self.assertEqual(d["source"], "https://example.invalid/A")
        self.assertEqual(d["checked"], engine.CHECKED)
        self.assertEqual(d["label"], "Warning")

    def test_context_reads_the_manifest_and_text(self):
        root = self.plugin(files={"bin.dat": b"\0\1\2"})
        ctx = engine.Context(engine.layout.read_layout(root), engine.Options())
        self.assertEqual(ctx.manifest["name"], "release-notes-helper-dummy")
        self.assertIsNone(ctx.text("bin.dat"))
        self.assertIn("dummy plugin", ctx.text("README.md"))

    def test_context_reports_a_broken_manifest(self):
        root = self.plugin(manifest="{not json")
        ctx = engine.Context(engine.layout.read_layout(root), engine.Options())
        self.assertIsNone(ctx.manifest)
        self.assertNotEqual(ctx.manifest_error, "missing")

    def test_mask_never_shows_the_whole_secret(self):
        secret = "abcd" + "efghijklmnopqrstuvwxyz"
        masked = engine.mask(secret)
        self.assertTrue(masked.startswith("abcd"))
        self.assertNotIn(secret[4:], masked)
        self.assertEqual(engine.mask("short"), "*****")

    def test_code_parts(self):
        md = "Text `inline` more\n\n```bash\nrun this\n```\n\n!`dyn line`\n"
        parts = engine.code_parts(md)
        self.assertIn("inline", parts)
        self.assertIn("run this", parts)
        self.assertIn("dyn line", parts)
        self.assertNotIn("Text", engine.strip_code(md) and parts)


if __name__ == "__main__":
    unittest.main()
