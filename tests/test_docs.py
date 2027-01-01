"""Generated pages and user documents. Nothing here needs docs/multiplatform to exist."""
import io
import json
import os
import re
import sys
import unittest
from contextlib import redirect_stderr

from submitready import api
from submitready.core import contract, sources
from tests import helpers

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import gen_docs  # noqa: E402

USER_DOCS = ("cli-reference", "integration-guide", "json-contract", "migration", "python-api")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


class GeneratorTest(helpers.PluginTest):
    def test_the_pages_hold_every_rule_and_source(self):
        pages = gen_docs.pages()
        for rule in api.list_rules():
            self.assertIn("### %s " % rule["id"], pages["rule-reference.md"])
        for source in sources.SOURCES:
            self.assertIn("## %s: " % source.id, pages["source-registry.md"])
        self.assertEqual(pages, gen_docs.pages())

    def test_writing_then_checking(self):
        out = os.path.join(self.tmp, "pages")
        self.assertEqual(gen_docs.main([out]), 0)
        self.assertEqual(gen_docs.main(["--check", out]), 0)
        helpers.put(out, "source-registry.md", "old\n")
        with redirect_stderr(io.StringIO()) as err:
            self.assertEqual(gen_docs.main(["--check", out]), 1)
        self.assertIn("source-registry.md", err.getvalue())

    def test_bad_arguments(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual([gen_docs.main([]), gen_docs.main(["--check"]), gen_docs.main(["--x"])], [3, 3, 3])


class UserDocumentTest(unittest.TestCase):
    def test_they_are_there_and_the_readme_links_them(self):
        readme = read("README.md")
        for name in USER_DOCS:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, "docs", name + ".md")), name)
            self.assertIn("(docs/%s.md)" % name, readme)

    def test_the_json_and_command_pages_are_current(self):
        self.assertIn("schema version %s" % contract.SCHEMA_VERSION, read("docs", "json-contract.md"))
        cli = read("docs", "cli-reference.md")
        for option in ("--target", "--format", "--out", "--replace", "--verified", "--fix-to", "--strict-freshness",
                       "--as-of", "--review-days"):
            self.assertIn(option, cli)
        schema = json.loads(read("submitready", "schema", "report.schema.json"))
        page = read("docs", "json-contract.md")
        for field in schema["$defs"]["finding"]["properties"]:
            self.assertIn(field, page, field)
        self.assertIn(contract.RULESET_VERSION, read("docs", "migration.md"))

    def test_nothing_shipped_needs_the_development_documents(self):
        """docs/multiplatform is left out of main: no link or path outside it may point in."""
        places = ["README.md", "CHANGELOG.md", "PRIVACY.md"]
        for folder in ("docs", "skills", "submitready", "scripts", "examples", "tests"):
            for base, dirs, files in os.walk(os.path.join(ROOT, folder)):
                dirs[:] = [d for d in dirs if d not in ("multiplatform", "__pycache__")]
                places += [os.path.relpath(os.path.join(base, f), ROOT) for f in files
                           if f.endswith((".md", ".py", ".js", ".sh", ".json")) and f != "INDEX.md"]
        pointer = re.compile(r"\]\([^)]*multiplatform|docs/multiplatform/[\w-]")
        bad = [p for p in places if os.path.isfile(os.path.join(ROOT, p)) and p.replace(os.sep, "/") !=
               "tests/test_docs.py" and pointer.search(read(p))]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
