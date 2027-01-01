"""Rule metadata, the source registry, freshness and finding keys."""
import ast
import copy
import datetime
import glob
import importlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from submitready import api
from submitready.core import contract, engine, evidence, sources
from submitready.rules import load
from tests import helpers
from tests.test_api_and_command import command, follows_schema
from tests.test_contract import messy
from tests.test_rule_examples import EXAMPLES

LATER = datetime.date(2030, 1, 1)
CHECKED = datetime.date(2027, 1, 2)
RULE_FILES = sorted(glob.glob(os.path.join(helpers.ROOT, "submitready", "rules", "*.py")))


def broken(**changes):
    """L01 with its metadata changed."""
    r = copy.copy(load()["L01"])
    r.meta = dict(r.meta, **changes)
    return evidence.metadata_problems([r])


class MetadataTest(unittest.TestCase):
    def test_every_rule_is_complete(self):
        rules = load()
        self.assertEqual(evidence.metadata_problems(rules.values()), [])
        self.assertEqual(sorted(engine.CATALOGUE), sorted(rules))

    def test_missing_metadata_is_found(self):
        r = copy.copy(load()["L01"])
        r.meta = None
        self.assertEqual(evidence.metadata_problems([r]), ["L01 has no metadata"])
        for field in evidence.FIELDS:
            with self.subTest(field=field):
                self.assertIn("L01 has no %s" % field, broken(**{field: ""}))

    def test_words_outside_the_lists_are_found(self):
        for field in ("category", "confidence", "action", "automatic", "publisher"):
            with self.subTest(field=field):
                self.assertIn("L01 has an unknown %s: sure" % field, broken(**{field: "sure"}))

    def test_a_source_that_is_not_registered_is_found(self):
        self.assertEqual(broken(also=[evidence.Basis("https://example.com/page")]),
                         ["L01 names a source that is not registered: https://example.com/page"])
        self.assertEqual(broken(also=[evidence.Basis("CL-CHECK", "rumour")]),
                         ["L01 has an unknown evidence type: rumour"])

    def test_conflicting_evidence_rules_out_high(self):
        against = [evidence.Basis("CL-BUILD", conflicts=True)]
        self.assertEqual(broken(conflicts="two pages disagree", confidence="high", also=against),
                         ["L01 has conflicting evidence, which rules out high confidence"])
        self.assertEqual(broken(conflicts="two pages disagree", confidence="medium", also=against), [])
        for half in ({"conflicts": "two pages disagree"}, {"also": against}):
            self.assertIn("L01 must say what conflicts and mark the source that does",
                          broken(confidence="medium", **half))
        for r in load().values():
            if r.meta["conflicts"]:
                self.assertNotEqual(r.confidence, "high", r.id)

    def test_a_source_that_disagrees_is_not_shown_as_support(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = helpers.write_plugin(tmp, **EXAMPLES["B01"][1])
            report = api.check(root, as_of="2027-01-02")
        links = [f for f in report.findings if f["rule"] == "B01"][0]["evidence"]
        self.assertEqual({x["source_id"]: x["conflicts"] for x in links}, {"CL-ISSUE-7024": False, "CL-CHECK": True})
        listed = [r for r in api.list_rules() if r["id"] == "B01"][0]["evidence"]
        self.assertEqual([x["conflicts"] for x in listed], [False, True])
        md = report.render("md")
        self.assertRegex(md, "Disagrees with the result of [A-Z0-9, ]*B01")

    def test_what_a_verified_publisher_gets_is_stated_where_it_differs(self):
        pinned = {"files": {"scripts/run.sh": "#!/bin/sh\n%s -y some-package@1.2.3\n" % helpers.NPX}}
        differ = set()
        with tempfile.TemporaryDirectory() as tmp:
            for rule_id, (_, bad) in EXAMPLES.items():
                root = helpers.write_plugin(os.path.join(tmp, rule_id), **(pinned if rule_id == "B09" else bad))
                seen = [[f.severity for f in engine.run(root, engine.Options(v), [load()[rule_id]]).findings]
                        for v in (False, True)]
                if seen[0] != seen[1]:
                    differ.add(rule_id)
        self.assertEqual(differ, {r.id for r in load().values() if r.meta["verified_effect"]})

    def test_community_evidence_alone_is_never_high(self):
        r = copy.copy(load()["B01"])
        r.meta = dict(r.meta, confidence="high", conflicts="", also=[], publisher="all")
        self.assertEqual(evidence.metadata_problems([r]), ["B01 cannot be high on this evidence alone"])

    def test_unknown_confidence_is_allowed_and_is_the_default_without_metadata(self):
        self.assertEqual(broken(confidence="unknown"), [])
        own = engine.Rule("L99", "x", "block", "a page nobody registered", "x", None)
        self.assertEqual(own.confidence, "unknown")
        finding = engine.Finding(own, "block", None, "x")
        finding.id = "x"
        shown = finding.as_dict()
        self.assertEqual((shown["confidence"], shown["evidence_type"], shown["official_source"], shown["stale"]),
                         ("unknown", "unknown", None, True))
        self.assertEqual(shown["evidence"][0]["type"], "unknown")

    def test_byterive_advice_is_never_called_official(self):
        rules = load()
        for rule_id in ("L31", "L32"):
            link = rules[rule_id].links()[0]
            self.assertEqual(evidence.kind_of(link), "byterive_recommendation")
        self.assertIsNone(evidence.source("BR-HOUSE").url)

    def test_named_tests_exist(self):
        for r in load().values():
            for name in (r.meta["passing_test"], r.meta["failing_test"]):
                with self.subTest(test=name):
                    module, cls, method = name.split(".")
                    found = getattr(getattr(importlib.import_module("tests." + module), cls), method, None)
                    self.assertTrue(callable(found), "%s has no such test" % r.id)

    def test_a_missing_test_is_noticed(self):
        self.assertIn("L01 has no failing_test", broken(failing_test=""))
        self.assertFalse(hasattr(importlib.import_module("tests.test_rule_examples").RuleExamples, "test_Z99_fails"))
        self.assertEqual(sorted(r for r in load() if r not in EXAMPLES), ["L05", "L06", "L07", "L11", "L13"])


class SourceTest(unittest.TestCase):
    def test_every_source_is_complete(self):
        ids = [s.id for s in sources.SOURCES]
        self.assertEqual(len(ids), len(set(ids)))
        for s in sources.SOURCES:
            with self.subTest(source=s.id):
                self.assertTrue(s.platform and s.title and s.ref)
                self.assertIn(s.type, evidence.TYPES)
                self.assertIn(s.kind, tuple(evidence.REVIEW_DAYS) + ("internal",))
                datetime.date.fromisoformat(s.checked)
                self.assertEqual(s.url is None, s.kind == "internal")

    def test_every_source_has_rules(self):
        used = evidence.rules_by_source(load().values())
        self.assertEqual([k for k, v in used.items() if not v], [])
        self.assertIn("B01", used["CL-ISSUE-7024"])


class FreshnessTest(helpers.PluginTest):
    def test_the_defaults_and_the_day_a_source_falls_due(self):
        self.assertEqual(evidence.REVIEW_DAYS, {"policy": 30, "technical": 90, "format": 180})
        src = evidence.source("CL-CHECK")
        due = CHECKED + datetime.timedelta(days=30)
        self.assertEqual(evidence.Freshness(due).due(src), due)
        self.assertFalse(evidence.Freshness(due).stale(src))
        self.assertTrue(evidence.Freshness(due + datetime.timedelta(days=1)).stale(src))

    def test_intervals_can_be_changed(self):
        src = evidence.source("CL-CHECK")
        self.assertTrue(evidence.Freshness("2027-01-05", {"policy": 1}).stale(src))
        self.assertFalse(evidence.Freshness("2027-06-01", {"policy": 365}).stale(src))
        for bad in ({"weekly": 1}, {"policy": -1}, {"policy": "1"}):
            with self.assertRaises(ValueError):
                evidence.Freshness(review_days=bad)

    def test_our_own_advice_never_goes_stale(self):
        self.assertFalse(evidence.Freshness(LATER).stale(evidence.source("BR-HOUSE")))

    def test_staleness_is_shown_and_does_not_change_the_verdict(self):
        root = self.plugin()
        fresh = api.check(root, as_of=CHECKED)
        old = api.check(root, as_of=LATER)
        self.assertEqual((old.exit_code, old.technical_verdict), (fresh.exit_code, "passed"))
        self.assertEqual(fresh.data["freshness"]["stale_sources"], [])
        stale = {s["source_id"]: s for s in old.data["freshness"]["stale_sources"]}
        self.assertIn("CL-CHECK", stale)
        self.assertNotIn("BR-HOUSE", stale)
        self.assertEqual(stale["CL-CHECK"]["due"], "2027-02-01")
        self.assertIn("L01", stale["CL-CHECK"]["rules"])
        self.assertIn("## Stale evidence", old.render("md"))
        self.assertIn("stale evidence: CL-CHECK", old.render("text"))
        self.assertNotIn("Stale evidence", fresh.render("md"))
        follows_schema(self, old.data)

    def test_a_finding_says_when_its_evidence_is_stale(self):
        root = self.plugin(readme="Short.\n")
        for day, stale in ((CHECKED, False), (LATER, True)):
            finding = [f for f in api.check(root, as_of=day).findings if f["rule"] == "L15"][0]
            self.assertEqual(finding["stale"], stale)
            self.assertEqual(finding["evidence"][0]["stale"], stale)

    def test_strict_mode_turns_a_pass_into_incomplete(self):
        root = self.plugin()
        self.assertEqual(api.check(root, as_of=CHECKED, strict_freshness=True).exit_code, 0)
        report = api.check(root, as_of=LATER, strict_freshness=True)
        self.assertEqual((report.exit_code, report.technical_verdict), (4, "incomplete"))
        self.assertIn("past the review date", report.verdict)
        self.assertIn("--strict-freshness", report.data["revalidate"]["command"])

    def test_strict_mode_does_not_soften_a_block(self):
        root = self.plugin(readme=None)
        self.assertEqual(api.check(root, as_of=LATER, strict_freshness=True).exit_code, 2)

    def test_the_command_options(self):
        root = self.plugin()
        code, out, _ = command("check", root, "--format", "json", "--as-of", "2030-01-01", "--strict-freshness")
        self.assertEqual((code, json.loads(out)["freshness"]["as_of"]), (4, "2030-01-01"))
        code, out, _ = command("check", root, "--format", "json", "--as-of", "2027-01-05", "--review-days",
                               "policy=1", "--strict-freshness")
        self.assertEqual((code, json.loads(out)["freshness"]["review_days"]["policy"]), (4, 1))
        for bad in (["--review-days", "policy"], ["--review-days", "weekly=2"], ["--as-of", "soon"]):
            with self.subTest(bad=bad):
                self.assertEqual(command("check", root, *bad)[0], 3)

    def test_the_checked_plugin_cannot_set_the_intervals(self):
        root = self.plugin(manifest=helpers.good_manifest(metadata={"review_days": {"policy": 9999}}))
        self.assertEqual(api.check(root, as_of=LATER).data["freshness"]["review_days"], evidence.REVIEW_DAYS)


def every_finding(tmp):
    """(root, rule id) for each failing example, and the messy plugin."""
    out = []
    for rule_id, (_, bad) in sorted(EXAMPLES.items()):
        out.append((helpers.write_plugin(os.path.join(tmp, rule_id), **bad), None))
    out.append((messy(os.path.join(tmp, "messy")), None))
    return [root for root, _ in out]


class KeyTest(helpers.PluginTest):
    def test_every_rule_yields_through_found(self):
        yields = 0
        for path in RULE_FILES:
            with open(path, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            for func in tree.body:
                if not (isinstance(func, ast.FunctionDef) and any(
                        isinstance(d, ast.Call) and getattr(d.func, "id", "") == "rule" for d in func.decorator_list)):
                    continue
                for node in ast.walk(func):
                    if isinstance(node, ast.Yield):
                        yields += 1
                        self.assertTrue(isinstance(node.value, ast.Call)
                                        and getattr(node.value.func, "id", "") == "found",
                                        "%s line %d" % (os.path.basename(path), node.lineno))
        self.assertGreater(yields, 100)

    def test_rewording_every_message_keeps_every_id(self):
        roots = every_finding(self.tmp)
        before = [[f.id for f in self.run_rules(root).findings] for root in roots]
        real = engine.Finding

        def reworded(r, severity, path, detail, *args, **kwargs):
            return real(r, severity, path, "entirely different words 12345", *args, **kwargs)

        with mock.patch.object(engine, "Finding", reworded):
            after = [[f.id for f in self.run_rules(root).findings] for root in roots]
        self.assertEqual([sorted(a) for a in after], [sorted(b) for b in before])
        self.assertGreater(sum(map(len, before)), 60)

    def test_ids_are_the_same_on_a_second_run_and_with_another_hash_seed(self):
        root = messy(os.path.join(self.tmp, "m"))
        here = [f.id for f in self.run_rules(root).findings]
        self.assertEqual(here, [f.id for f in self.run_rules(root).findings])
        for seed in ("1", "2"):
            out = subprocess.run([sys.executable, "-I", os.path.join(helpers.SCRIPTS, "preflight.py"), root,
                                  "--format", "json"], capture_output=True, env=dict(os.environ, PYTHONHASHSEED=seed))
            self.assertEqual([f["id"] for f in json.loads(out.stdout)["findings"]], here)

    def test_a_grouped_finding_keeps_its_id_when_the_first_file_changes(self):
        root = self.plugin(files={"scripts/b.py": "1\n"})
        before = {f.rule.id: f.id for f in self.findings(root) if f.rule.id in ("L28", "B17")}
        helpers.put(root, "scripts/a.py", "1\n")
        after = {f.rule.id: f.id for f in self.findings(root) if f.rule.id in ("L28", "B17")}
        self.assertEqual(before, after)
        self.assertEqual(sorted(before), ["B17", "L28"])

    def test_no_key_holds_a_credential(self):
        value = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"
        root = self.plugin(files={".mcp.json": json.dumps({"mcpServers": {"x": {
            "command": helpers.NPX, "args": ["https://user:%s@example.com/p" % value],
            "headers": {"Authorization": value}}}}), "notes.md": "key %s\n" % value})
        found = self.run_rules(root).findings
        self.assertTrue(found)
        for f in found:
            self.assertNotIn(value, f.key)


class ConsistencyTest(helpers.PluginTest):
    def test_the_api_and_the_command_agree_on_the_metadata(self):
        code, out, _ = command("rules", "list", "--format", "json")
        data = json.loads(out)
        self.assertEqual((code, data["rules"]), (0, api.list_rules()))
        self.assertEqual((data["schema_version"], data["ruleset_version"]), ("1.1", contract.RULESET_VERSION))
        for r in data["rules"]:
            for field in ("id", "platform", "category", "severity", "description", "publisher_level",
                          "manifest_versions", "evidence", "confidence", "last_verified", "fix", "remediation",
                          "tests"):
                self.assertTrue(r[field], (r["id"], field))

    def test_the_api_and_the_command_give_the_same_findings(self):
        root = messy(os.path.join(self.tmp, "m"))
        _, out, _ = command("check", root, "--format", "json", "--as-of", "2027-01-05")
        report = api.check(root, as_of="2027-01-05").data
        self.assertEqual(json.loads(out)["findings"], report["findings"])
        self.assertEqual(json.loads(out)["freshness"], report["freshness"])


if __name__ == "__main__":
    unittest.main()
