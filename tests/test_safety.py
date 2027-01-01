"""Nothing from the inspected folder runs, links are not followed, secrets are masked, nothing changes."""
import ast
import json
import os
import shutil
import subprocess
import sys
import unittest
from unittest import mock

from tests import helpers
from tests.test_report_and_cli import run_cli
from submitready.core import layout
from submitready.core import report

PREFLIGHT = os.path.join(helpers.SCRIPTS, "preflight.py")
TOKEN = "ghp_" + "Qw3" * 12
PASSWORD = "s3cr3t" + "-Passw0rd-99"
WINDOWS = os.name == "nt"


class NothingRunsTest(helpers.PluginTest):
    def test_scripts_hooks_and_planted_modules_do_not_run(self):
        marker = os.path.join(self.tmp, "ran")
        python = "open(%r, 'w').write('x')\n" % marker
        shell = "#!/bin/sh\necho x > '%s'\n" % marker.replace("\\", "/")
        hooks = {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "sh ./go.sh"}]}]}}
        files = {name: python for name in ("json.py", "re.py", "report.py", "engine.py", "layout.py",
                                           "sitecustomize.py", "scripts/run.py")}
        files.update({"go.sh": shell, "hooks/hooks.json": json.dumps(hooks), "git.bat": "echo x > " + marker})
        root = self.plugin(files=files)
        before = helpers.snapshot(root)
        for extra in ([], ["--fix-to", os.path.join(self.tmp, "fixed")]):
            p = subprocess.run([sys.executable, PREFLIGHT, "."] + extra, cwd=root, capture_output=True)
            self.assertIn(p.returncode, (0, 1, 2), p.stderr)
        self.assertFalse(os.path.exists(marker))
        self.assertEqual(helpers.snapshot(root), before)

    @unittest.skipUnless(WINDOWS and helpers.has_git(), "Windows looks for programs in the current folder")
    def test_a_git_exe_in_the_current_folder_is_not_used(self):
        root = self.plugin()
        helpers.git_init(root)
        shutil.copy(os.path.join(os.environ["SystemRoot"], "System32", "whoami.exe"), os.path.join(root, "git.exe"))
        code = ("import sys; sys.path.insert(0, %r); from submitready.core import layout; print(layout.read_layout('.').from_git)"
                % helpers.ROOT)
        # Some shells set this variable, which hides the problem; a normal terminal does not.
        env = {k: v for k, v in os.environ.items() if k.upper() != "NODEFAULTCURRENTDIRECTORYINEXEPATH"}
        p = subprocess.run([sys.executable, "-c", code], cwd=root, capture_output=True, text=True, env=env)
        self.assertEqual(p.stdout.strip(), "True", p.stderr)

    @unittest.skipUnless(not WINDOWS and helpers.has_git(), "needs a POSIX shell")
    def test_a_git_script_reached_through_a_relative_path_entry_is_not_used(self):
        marker = os.path.join(self.tmp, "ran")
        root = self.plugin(files={"git": "#!/bin/sh\necho x > '%s'\n" % marker})
        os.chmod(os.path.join(root, "git"), 0o755)
        with mock.patch.dict(os.environ, {"PATH": "." + os.pathsep + root + os.pathsep + os.environ["PATH"]}):
            run_cli(root)
        self.assertFalse(os.path.exists(marker))

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_git_variables_from_the_caller_are_ignored(self):
        root = self.plugin()
        helpers.git_init(root)
        other = os.path.join(self.tmp, "other")
        helpers.put(other, "x.txt", "x")
        helpers.git_init(other)
        with mock.patch.dict(os.environ, {"GIT_DIR": os.path.join(other, ".git"), "GIT_WORK_TREE": other}):
            lay = layout.read_layout(root)
        self.assertIn("README.md", lay.files)

    @unittest.skipUnless(helpers.has_git(), "needs git")
    def test_commands_in_the_repository_config_do_not_run(self):
        marker = os.path.join(self.tmp, "ran").replace("\\", "/")
        command = "echo x > '%s'" % marker
        root = self.plugin(files={".gitattributes": "*.md filter=evil\n"})
        helpers.git_init(root)
        for key in ("core.fsmonitor", "filter.evil.clean", "filter.evil.smudge", "core.pager"):
            subprocess.run(["git", "-C", root, "config", key, command], check=True)
        # The control: plain git does run the configured command, so the setup is real.
        subprocess.run(["git", "-C", root, "status"], capture_output=True)
        self.assertTrue(os.path.exists(marker))
        os.remove(marker)
        run_cli(root, "--fix-to", os.path.join(self.tmp, "fixed"))
        self.assertFalse(os.path.exists(marker))

    def test_no_script_imports_a_network_module(self):
        banned = {"socket", "ssl", "http", "urllib", "urllib3", "ftplib", "smtplib", "requests", "httpx"}
        paths = [os.path.join(folder, name) for top in ("scripts", "submitready")
                 for folder, _, files in os.walk(os.path.join(helpers.ROOT, top))
                 for name in files if name.endswith(".py")]
        self.assertGreater(len(paths), 14)
        for path in paths:
            name = os.path.relpath(path, helpers.ROOT)
            with open(path, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            for node in ast.walk(tree):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                    [node.module or ""] if isinstance(node, ast.ImportFrom) else []
                self.assertEqual([n for n in names if n.split(".")[0] in banned], [], name)


@unittest.skipUnless(WINDOWS, "junctions are a Windows feature")
class JunctionTest(helpers.PluginTest):
    def junction(self, root, name="linked"):
        outside = os.path.join(self.tmp, "outside")
        helpers.put(outside, "private-name.md", "token %s\n" % TOKEN)
        helpers.put(outside, ".claude-plugin/plugin.json", "{}")
        link = os.path.join(root, name)
        subprocess.run(["cmd", "/c", "mklink", "/J", link, outside], check=True, capture_output=True)
        self.addCleanup(lambda: os.path.exists(link) and os.rmdir(link))
        return outside

    def test_a_junction_is_a_link_and_is_not_entered(self):
        root = self.plugin()
        self.junction(root)
        for mode in ("walk", "git"):
            if mode == "git":
                helpers.git_init(root) if helpers.has_git() else None
            with self.subTest(mode=mode):
                res = self.run_rules(root)
                text = report.as_json(res)
                self.assertNotIn("private-name", text)
                self.assertNotIn(TOKEN[:4] + "...", text)
                self.assertRule(root, "L09", contains="link")

    def test_plugins_are_not_looked_for_through_a_junction(self):
        top = os.path.join(self.tmp, "repo")
        os.makedirs(top)
        self.junction(top)
        self.assertEqual(layout.find_plugins(top), [])


class MaskingTest(helpers.PluginTest):
    def test_credentials_in_commands_urls_and_front_matter_are_masked(self):
        hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command":
                 "curl -H 'Authorization: Bearer %s' https://example.com/$HOME" % TOKEN}]}]}}
        servers = {"mcpServers": {
            "remote": {"type": "http", "url": "http://user:%s@example.com/x" % PASSWORD},
            "other": {"type": "http", "url": "http://example.com/x?api_key=%s" % PASSWORD},
            "local": {"command": "node", "args": ["--token=%s" % PASSWORD]}}}
        root = self.plugin(files={"hooks/hooks.json": json.dumps(hooks), ".mcp.json": json.dumps(servers),
                                  "skills/x/SKILL.md": "---\nname: x\n%s\n---\n" % TOKEN},
                           manifest=helpers.good_manifest(displayName="Helper " + TOKEN))
        res = self.run_rules(root)
        self.assertTrue([f for f in res.findings if f.rule.id in ("B01", "B03", "B05", "L25")])
        for fmt in ("md", "text", "json"):
            out = run_cli(root, "--format", fmt)[1]
            self.assertNotIn(TOKEN, out, fmt)
            self.assertNotIn(TOKEN[:20], out, fmt)
            self.assertNotIn(PASSWORD, out, fmt)


if __name__ == "__main__":
    unittest.main()
