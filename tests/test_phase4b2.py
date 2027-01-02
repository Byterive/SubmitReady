"""Phase 4B.2: option values in hooks, exec-form hook arguments, helper and monitor disclosure, block quotes
and one missing file reported by two rules."""
import json
import os
import unittest

from submitready.core import engine, report
from submitready.rules import manifest as manifest_rules
from tests import helpers
from tests.test_phase4b1 import Case, CURL, OPTION, PIPE, ROOT, URL, WORDS, helper, monitors

REMOTE_HOOK = {"type": "http", "url": URL}


def hooks(*found):
    return {"hooks/hooks.json": json.dumps({"hooks": {"Stop": [{"hooks": list(found)}]}})}


def command(text, *args, **extra):
    hook = dict({"type": "command", "command": text}, **extra)
    if args:
        hook["args"] = list(args)
    return hook


class ShellFormOptionTest(Case):
    def test_a_shell_form_hook_is_reported(self):
        for text in ("notify " + OPTION, 'notify "%s"' % OPTION):
            found = self.got("B27", hooks(command(text)))
            self.assertEqual([s for s, _ in found], ["block"], text)
            self.assertTrue(found[0][1].startswith("hook:Stop:notify"), found)

    def test_a_hook_declared_in_the_manifest_is_reported_too(self):
        inline = {"hooks": {"Stop": [{"hooks": [command("notify " + OPTION)]}]}}
        self.assertEqual(len(self.got("B27", manifest=helpers.good_manifest(hooks=inline))), 1)

    def test_exec_form_and_other_ways_are_not_reported(self):
        for hook in (command("notify", OPTION), command(OPTION, "go"), command("notify " + OPTION, args=[]),
                     command("notify $CLAUDE_PLUGIN_OPTION_TOKEN"), command("notify"),
                     {"type": "prompt", "prompt": "Use " + OPTION}):
            self.assertEqual(self.got("B27", hooks(hook)), [], hook)

    def test_valid_exec_form_values_pass_the_path_rule(self):
        self.assertEqual(self.got("B03", hooks(command("notify", "--token", OPTION))), [])

    def test_it_is_a_runtime_failure_and_says_so(self):
        finding = self.result("B27", hooks(command("notify " + OPTION))).findings[0]
        self.assertIn("fails the hook", finding.detail)
        self.assertEqual(finding.links()[0].source, "https://code.claude.com/docs/en/hooks")


class ExecFormArgsTest(Case):
    def test_paths_and_variables_in_args_are_read(self):
        for args, key in ((["$HOME/x.sh"], "variable:$HOME:run $HOME/x.sh"),
                          (["*.sh"], "wildcard:run *.sh")):
            self.assertEqual(self.got("B03", hooks(command("run", *args))), [("block", key)], args)
        self.assertTrue(self.got("B04", hooks(command("sh", ROOT + "/../x.sh"))))

    def test_a_finding_the_command_alone_gave_keeps_its_id(self):
        before = self.result("B03", hooks(command("$HOME/run"))).findings[0].id
        after = self.result("B03", hooks(command("$HOME/run", "--all"))).findings[0].id
        self.assertEqual(before, after)

    def test_a_program_that_is_not_a_shell_script_is_held(self):
        files = hooks(command("node", ROOT + "/scripts/format.js", "--fix"))
        files["scripts/format.js"] = "console.log('ok')\n"
        self.assertEqual(self.got("B08", files), [("hold", "not-shell:scripts/format.js")])

    def test_one_argument_is_one_path(self):
        files = hooks(command("sh", ROOT + "/my dir/x.sh"))
        files["my dir/x.sh"] = "#!/bin/sh\necho ok\n"
        for rule_id in ("B03", "B04", "B08"):
            self.assertEqual(self.got(rule_id, files), [], rule_id)
        self.assertEqual(self.got("B08", hooks(command("node", ROOT + "/my dir/x.js"))),
                         [("hold", "not-shell:my dir/x.js")])

    def test_launchers_installs_and_piped_downloads_in_args_are_seen(self):
        self.assertTrue(self.got("B09", hooks(command("npx", "-y", "some-package@latest"))))
        self.assertTrue(self.got("B10", hooks(command("npm", "in" + "stall", "some-package"))))
        self.assertTrue([k for _, k in self.got("B24", hooks(command("bash", "-c", CURL + PIPE))) if k.startswith("piped:")])

    def test_a_secret_argument_is_masked(self):
        value = "abcd1234" + "efgh5678"
        finding = self.result("B03", hooks(command("run", "--token", value, "$HOME"))).findings[0]
        self.assertNotIn(value, finding.detail + finding.key)

    def test_args_that_are_not_text_are_not_a_pass(self):
        files = hooks({"type": "command", "command": "run", "args": {"a": 1}})
        result = engine.run(self.build(files), engine.Options(True))
        self.assertTrue([f for f in result.findings if f.rule.id == "L32"])
        self.assertIn(result.exit_code(), (1, 4))  # never clean
        self.assertEqual(self.got("L32", hooks(command("run", "a", "b"))), [])


class DisclosureTest(Case):
    def readme(self, extra):
        return helpers.GOOD_README.replace("sends nothing anywhere", "stays small") + extra + "\n"

    def test_network_use_by_helper_and_monitor(self):
        quiet = self.readme("")
        for files, key in ((helper(CURL), "undisclosed:helper:api"),
                           ({"monitors/monitors.json": monitors(CURL)}, "undisclosed:monitor:watch")):
            self.assertEqual(self.got("B15", files, readme=quiet), [("warning", key)])
            self.assertEqual([s for s, _ in self.got("B15", files, readme=self.readme("It uses the network."))],
                             ["note"])
        self.assertEqual(self.got("B15", helper("node " + ROOT + "/h.js"), readme=quiet), [])

    def test_the_readme_names_helpers_and_monitors(self):
        for files, key, words in ((helper("get-headers"), "helper", "A headers helper signs requests for api."),
                                  ({"monitors/monitors.json": monitors("tail log")}, "monitor",
                                   "A monitor reads the log.")):
            silent = self.got("B17", files, readme=self.readme("It has an api server."))
            self.assertEqual(silent, [("warning", key)])
            self.assertEqual(self.got("B17", files, readme=self.readme("api. " + words)), [])


class BlockQuoteTest(unittest.TestCase):
    def visible(self, text):
        return manifest_rules._count(manifest_rules.strip_blocks(manifest_rules.without_indented_code(text)))

    def test_quoted_text_counts(self):
        for text in ("> %s\n", ">%s\n", "> > %s\n", "Text\n> %s\n", "- Item\n\n  > %s\n", "> - item\n>\n>   %s\n",
                     "> quoted\n    %s\n", "> quoted\nlazy\n    %s\n", "> Text\n>     %s\n",
                     "> ```\n> a\n\n%s\n\n```\nb\n```\n", "```\na\n```\n> %s\n"):
            self.assertGreaterEqual(self.visible(text % WORDS), 45, repr(text))

    def test_quoted_code_does_not_count(self):
        for text in ("> ```\n> %s\n> ```\n", "> ~~~\n> %s\n> ~~~\n", "> ```\n> %s\n", ">     %s\n",
                     "> Text\n>\n>     %s\n", "> > ```\n> > %s\n> > ```\n", "Text\n\n    > %s\n",
                     "```\n> %s\n```\n", "> # Title\n\n    %s\n"):
            self.assertLess(self.visible(text % WORDS), 45, repr(text))

    def test_hostile_nesting_does_not_crash(self):
        self.assertTrue(manifest_rules.without_indented_code(">" * 5000 + " deep\n" + "~~~x\n" * 5000))

    def test_three_backticks_in_a_sentence_are_not_a_fence(self):
        self.assertGreaterEqual(self.visible("Run ```a``` now.\n\n%s\n" % WORDS), 45)


class OneMissingFileTest(Case):
    def run_both(self):
        root = self.build(manifest=helpers.good_manifest(mcpServers="./config.json"))
        result = engine.run(root)
        self.assertEqual(sorted(f.rule.id for f in result.findings if f.rule.id in ("L32", "L35")), ["L32", "L35"])
        return result

    def test_markdown_shows_one_row(self):
        text = report.markdown(self.run_both())
        rows = [line for line in text.splitlines() if line.startswith("|") and "L35" in line]
        self.assertEqual(len(rows), 1)
        self.assertIn("L32", rows[0])
        self.assertIn("one thing to fix", rows[0])

    def test_text_shows_both_with_one_fix(self):
        lines = report.text(self.run_both()).splitlines()
        start = next(i for i, line in enumerate(lines) if " L35 " in line or " L32 " in line)
        self.assertRegex(lines[start + 1], r" L3[25] ")
        self.assertIn("one thing to fix", lines[start + 2])
        self.assertIn("Either settles both", lines[start + 3])

    def test_json_and_verdict_keep_both(self):
        result = self.run_both()
        data = json.loads(report.as_json(result))
        self.assertTrue({"L32", "L35"} <= {f["rule"] for f in data["findings"]})
        self.assertEqual(result.exit_code(), 2)

    def test_a_broken_file_is_not_grouped_with_a_missing_one(self):
        root = self.build({"config.json": "{"},
                          manifest=helpers.good_manifest(mcpServers="./config.json", agents="./no.md"))
        self.assertNotIn("one thing to fix", report.text(engine.run(root)))


if __name__ == "__main__":
    unittest.main()
