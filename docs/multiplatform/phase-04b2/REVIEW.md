---
title: Phase 4B.2 review
summary: Option values and arguments in hooks, helper and monitor disclosure, block quotes, and one missing file reported once.
keywords: [review, phase 4B.2, hooks, user_config, block quotes]
status: draft
updated: 2027-01-02
---

# Phase 4B.2 review file

Rule set 2027.01.02.4, 63 rules (no new rule), report schema 1.1. Code commit 1c61ccb on `feature/multi-platform-validation`, compared with 1787f70. Nothing merged, published or submitted.

## What changed

| Item | Change | Effect |
| - | - | - |
| Q82 | B27 now reports a hook with no `args` whose command uses `${user_config.*}`. Source: the hooks reference (new registry entry CL-HOOKS). | runtime; block, exit 2 |
| Q83 | The command rules (B03, B04, B08, B09, B10, B24) read a hook's `args` together with its command. Through the same reading, B12 blocks when the only launcher is in `args`, and L09 treats a link or submodule that only `args` name as loaded. `${user_config.*}` in exec-form `command` or `args` is not reported. | as each rule |
| Q83 | A command hook whose `args` are not a list of text values is reported by L32. | house hold; exit 1 when nothing blocks |
| B15 | A headersHelper or monitor command that calls curl, wget or similar counts as network use. | warning, marked inferred |
| B17 | The README must mention a headersHelper and a monitor. Naming the server is not enough. | warning, marked inferred |
| L15 | Block quotes are read by what they hold: quoted text counts, quoted code does not, and a line continuing a quoted paragraph counts. | block as before |
| L32 + L35 | Same missing file: one Markdown row; in plain text both lines with one fix. Both findings, ids, counts, verdict, exit code and JSON are unchanged. | presentation only |

## Unchanged

- B01, B02 and B07: identical findings on 43 folders (probes and fixtures, including exec-form and shell-form hooks), with and without `--verified`. The three probes give the same results as before.
- 95 installed plugins: no difference in findings, ids or exit codes. Of them, 13 READMEs use block quotes. None has an exec-form hook, a monitor or a headersHelper, so this run says nothing about those paths; only the fixtures cover them.
- The saved JSON reports keep their old content. The one edit in the three `hooks` reports is the reworded B17 fix line.

## Cross-check with `claude plugin validate --profile directory`

The command passes a shell-form hook that uses `${user_config.*}`, and a hook whose `args` are an object. SubmitReady reports both. The first rests on the hooks reference ("fails with an error instead of running"), which describes run time; the second is SubmitReady's own hold.

## Judgement calls to check

1. The B27 fix advises `args`, not `$CLAUDE_PLUGIN_OPTION_<KEY>`. The hooks reference offers both, but the checklist refuses other variables in a hook command (B03). On Windows, exec form needs a real executable, so a `.cmd` shim such as an npm tool has to be run through `node`.
2. One exec-form argument that starts with `${CLAUDE_PLUGIN_ROOT}/` and ends like a folder or script is read as one path, spaces included.
3. A B03 finding that the command alone already gave keeps its id when `args` are now read too.
4. B17 accepts "headers helper", "headersHelper", "helper command" or "helper script", and "monitor".
5. In a quote, an unclosed fence runs to the end of the quote. Outside quotes an unclosed fence is still counted as before. Quotes nested deeper than 16 are read as plain text.
6. B03 now reports `$VAR`, `*` and `?` in exec-form `args`, although no shell expands them there. The checklist row says "in the command of a hook or an MCP server"; counting `args` as part of the command, as server `args` already are, is SubmitReady's reading, and the finding still cites the checklist.

## Tests

- `python -m unittest discover -s tests -t .`: 527 run, OK, 6 skipped (Windows).
- New: `tests/test_phase4b2.py`, with positive and negative fixtures for each change. Nothing in the fixtures is executed.
- `python -I scripts/preflight.py . --verified`: exit 0, nothing blocks or holds; warnings B21 and L30, notes L17 and L29.

## Requirement trace

| # | Requirement | Status | Evidence |
| - | - | - | - |
| R80 | Shell-form option values reported | done | ShellFormOptionTest |
| R81 | Exec-form args read; valid values allowed | done | ExecFormArgsTest, ShellFormOptionTest |
| R82 | B15 and B17 cover helpers and monitors | done | DisclosureTest |
| R83 | L15 block quotes | done | BlockQuoteTest |
| R84 | L32 and L35 grouped, both kept | done | OneMissingFileTest |
| R85 | Fixtures; never executed; runtime told apart | done | test_phase4b2, NeverRunTest; effect of B27 stays runtime |
| R86 | B01, B02, B07 unchanged | done | 43-folder comparison |
| R87 | Lite stays isolated | done | directory branch not touched |
| R88 | Suite, push, CI, report | done | CI run 53270567132 on b9ba59d: 527 tests, passed on Python 3.11 and 3.13 (3 skipped). Later commits change only tests and documents. |

## Remaining issues

- B15 still reads no hook command text, only scripts, HTTP hooks and now helpers and monitors. A hook that calls curl inline is not reported by it (open as Q84; not widened without approval).
- A server argument that is a path with spaces is still split by B08. Only hook arguments changed.
- Found while checking, and older than this phase: a `.gitmodules` with Windows line endings is read with the carriage return in the path, so L09 warns where it should block. Not changed (open as Q85).
- Portal evidence from the three probes is still pending; Phase 4B and the B07 question (Q80) wait for it.

## Code diff (1787f70 to 1c61ccb, source only)

````diff
diff --git a/skills/plugin-preflight/SKILL.md b/skills/plugin-preflight/SKILL.md
index f80b5e7..394e8a8 100644
--- a/skills/plugin-preflight/SKILL.md
+++ b/skills/plugin-preflight/SKILL.md
@@ -51,6 +51,7 @@ them. The checker only reads the plugin. It never changes the original folder.
 - Without Verified status the portal doesn't accept scripts, programs and some other files (L28).
   That comes from a portal report, not the published checklist, and SubmitReady checks only part of it.
 - Holds from rules L31 and L32 are SubmitReady's own, not the directory's. Say so.
+- An L35 and an L32 finding about the same missing file are one problem. Tell the user once, with one fix.
 - Findings from rules L35, L36, B26 and B27 are things Claude Code itself will not load or run, not published directory restrictions. Say so.
 - Environment files such as `.env` are never opened. Don't open one yourself to
   fill the gap; ask the person to check it.
diff --git a/submitready/core/configs.py b/submitready/core/configs.py
index c8433d4..053ec14 100644
--- a/submitready/core/configs.py
+++ b/submitready/core/configs.py
@@ -44,13 +44,20 @@ def _events_error(events):
     return None
 
 
-def _header_errors(events):
-    """("headers", reason) for HTTP hooks whose headers can't be read. The events have a sound shape."""
+def _text_list(value):
+    return isinstance(value, list) and all(isinstance(a, (str, int, float)) for a in value)
+
+
+def _hook_errors(events):
+    """(key, reason) for hook fields the rules can't read. The events have a sound shape."""
     for groups in events.values():
         for group in groups:
             for h in group["hooks"]:
                 if h.get("type") == "http" and h.get("headers") is not None and not isinstance(h["headers"], dict):
                     yield "headers", "has an HTTP hook whose headers are not an object"
+                if h.get("type", "command") == "command" and h.get("args") is not None \
+                        and not _text_list(h["args"]):
+                    yield "hooks", "has a command hook whose args are not a list of text values"
 
 
 def _server_errors(servers):
@@ -67,7 +74,7 @@ def _server_errors(servers):
         if "command" in cfg and not isinstance(cfg["command"], str):
             yield "mcpServers", "has a server whose command is not text"
         args = cfg.get("args")
-        if args is not None and not (isinstance(args, list) and all(isinstance(a, (str, int, float)) for a in args)):
+        if args is not None and not _text_list(args):
             yield "mcpServers", "has a server whose args are not a list of text values"
 
 
@@ -137,7 +144,7 @@ class _Finder:
             ctx.problem(path, "invalid", error)
             self.add(key, path, "invalid", error, not (is_default and key == "hooks" and top_level))
         elif key == "hooks" and isinstance(value.get("hooks"), dict):
-            self.fields(path, _header_errors(value["hooks"]))
+            self.fields(path, _hook_errors(value["hooks"]))
         elif key == "mcpServers":
             self.fields(path, _server_errors(value.get("mcpServers", value)))
 
@@ -150,7 +157,7 @@ class _Finder:
                 if error:
                     self.add(key, MANIFEST, "invalid", "%s %s" % (key, error), True)
                 else:
-                    self.fields(MANIFEST, _header_errors(events))
+                    self.fields(MANIFEST, _hook_errors(events))
             elif key == "mcpServers":
                 self.fields(MANIFEST, _server_errors(item))
             return
diff --git a/submitready/core/contract.py b/submitready/core/contract.py
index dd703f9..a44fc9f 100644
--- a/submitready/core/contract.py
+++ b/submitready/core/contract.py
@@ -10,7 +10,7 @@ from .. import __version__
 from .redact import redact
 
 SCHEMA_VERSION = "1.1"
-RULESET_VERSION = "2027.01.02.3"
+RULESET_VERSION = "2027.01.02.4"
 
 # "passed" means the local checks passed. It says nothing about the publisher or the review.
 BY_EXIT_CODE = {0: "passed", 1: "held", 2: "blocked", 3: "not_run", 4: "incomplete"}
diff --git a/submitready/core/engine.py b/submitready/core/engine.py
index ba75cce..b741ae2 100644
--- a/submitready/core/engine.py
+++ b/submitready/core/engine.py
@@ -45,6 +45,7 @@ SRC_VERIFIED_ISSUE = "https://github.com/anthropics/claude-plugins-official/issu
 SRC_MCP = "https://code.claude.com/docs/en/mcp"
 SRC_MODS = "https://code.claude.com/docs/en/plugins/mods/reference"
 SRC_LOADING = "https://code.claude.com/docs/en/plugins/loading"
+SRC_HOOKS = "https://code.claude.com/docs/en/hooks"
 SRC_COMPONENTS = "https://code.claude.com/docs/en/plugins/components"
 SRC_POLICY = "https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy"
 SRC_GIT_ATTRIBUTES = "https://git-scm.com/docs/gitattributes"
diff --git a/submitready/core/report.py b/submitready/core/report.py
index 19c1cee..baa503f 100644
--- a/submitready/core/report.py
+++ b/submitready/core/report.py
@@ -1,6 +1,7 @@
 """Turn a submitready result into a Markdown, plain-text or JSON report. Standard library only."""
 import json
 
+from . import configs
 from . import contract
 from . import evidence
 from .engine import CHECKED, LABELS, SEVERITIES
@@ -64,6 +65,35 @@ def verdict(result):
     return "Ready to validate in the portal: nothing blocks or holds."
 
 
+def _same_file(findings):
+    """{finding: the group it is shown in} for a component path that is missing (L35) and that a check needed to
+    read (L32). Both results stand; people are told it is one thing to fix."""
+    broken = {f.path: f for f in findings if f.rule.id == "L32" and f.key == "missing"}
+    groups = {}
+    for f in findings:
+        if f.rule.id == "L35" and f.key.startswith("missing:"):
+            other = broken.get(configs.normalize(f.key.split(":", 2)[2]))
+            if other is not None:
+                groups.setdefault(other.path, [other]).append(f)
+    return {f: group for group in groups.values() for f in group}
+
+
+def _grouped(findings):
+    """The findings in order, as lists: one file's related findings together, every other one alone."""
+    together, shown = _same_file(findings), set()
+    for f in findings:
+        group = together.get(f)
+        if group is None:
+            yield None, [f]
+        elif group[0].path not in shown:
+            shown.add(group[0].path)
+            yield group[0].path, [x for x in findings if together.get(x) is group]
+
+
+ONE_FILE = "One missing file, %s, reported by %s: one thing to fix."
+ONE_FIX = "Add the file, or take its path out of plugin.json. Either settles both."
+
+
 def _not_checked(result):
     """(what, status, why) for each check and file that was not covered."""
     rows = [(c["rule"], c["status"], c["reason"]) for c in result.incomplete()]
@@ -129,10 +159,19 @@ def markdown(result, manifest=None, changes=None, original=None, eligibility=Fal
     if result.findings:
         lines.append("| Result | Rule | Where | What we found | Fix |")
         lines.append("| - | - | - | - | - |")
-        for f in result.findings:
-            lines.append("| %s | %s %s | %s | %s | %s |" % (
-                LABELS[f.severity], f.rule.id, _cell(f.rule.title), _cell(f.path or "plugin"),
-                _cell(f.detail), _cell(f.rule.fix)))
+        for missing, group in _grouped(result.findings):
+            if missing is None:
+                f = group[0]
+                row = (LABELS[f.severity], "%s %s" % (f.rule.id, _cell(f.rule.title)), _cell(f.path or "plugin"),
+                       _cell(f.detail), _cell(f.rule.fix))
+            else:
+                ids = sorted({f.rule.id for f in group})
+                row = (" + ".join(LABELS[f.severity] for f in group),
+                       "<br>".join("%s %s" % (f.rule.id, _cell(f.rule.title)) for f in group),
+                       _cell(missing),
+                       "<br>".join([_cell(ONE_FILE % (missing, " and ".join(ids)))]
+                                   + [_cell("%s: %s" % (f.rule.id, f.detail)) for f in group]), ONE_FIX)
+            lines.append("| %s | %s | %s | %s | %s |" % row)
         lines.append("")
     rows = _not_checked(result)
     if rows:
@@ -181,9 +220,15 @@ def text(result, manifest=None, changes=None, original=None, eligibility=False):
                   "The findings and the exit code are the fixed copy's."]
     if eligibility:
         lines.append(ELIGIBILITY_LINE)
-    for f in result.findings:
-        lines.append("%-17s %s %-40s %s" % (LABELS[f.severity], f.rule.id, (f.path or "plugin")[:40], f.detail))
-        lines.append("%17s     fix: %s" % ("", f.rule.fix))
+    for missing, group in _grouped(result.findings):
+        for f in group:
+            lines.append("%-17s %s %-40s %s" % (LABELS[f.severity], f.rule.id, (f.path or "plugin")[:40], f.detail))
+        if missing is None:
+            lines.append("%17s     fix: %s" % ("", group[0].rule.fix))
+        else:
+            ids = sorted({f.rule.id for f in group})
+            lines.append("%17s     %s" % ("", ONE_FILE % (missing, " and ".join(ids))))
+            lines.append("%17s     fix: %s" % ("", ONE_FIX))
     for what, status, why in _not_checked(result):
         lines.append("not checked: %s (%s): %s" % (what, status, why))
     for change in changes or ():
diff --git a/submitready/core/sources.py b/submitready/core/sources.py
index 412c4e2..3df65f9 100644
--- a/submitready/core/sources.py
+++ b/submitready/core/sources.py
@@ -39,6 +39,10 @@ SOURCES = (
            "https://code.claude.com/docs/en/plugins/mods/reference", "Mods reference",
            "official", "technical", "2027-01-02", None,
            "Describes how a mod is declared. It says nothing about who may publish one."),
+    Source("CL-HOOKS", CLAUDE, "https://code.claude.com/docs/en/hooks",
+           "https://code.claude.com/docs/en/hooks", "Hooks reference",
+           "official", "technical", "2027-01-02", None,
+           "Says how a hook with args differs from one without, and where option values are filled in."),
     Source("CL-LOADING", CLAUDE, "https://code.claude.com/docs/en/plugins/loading",
            "https://code.claude.com/docs/en/plugins/loading", "How plugins load",
            "official", "technical", "2027-01-02", None,
diff --git a/submitready/rules/behaviour.py b/submitready/rules/behaviour.py
index 88e5f7a..ff9a9ff 100644
--- a/submitready/rules/behaviour.py
+++ b/submitready/rules/behaviour.py
@@ -50,30 +50,49 @@ def local_servers(ctx):
                             "organizations without Verified status (reported, not in the checklist)" % name, src)
 
 
+def _path_problems(cmd):
+    """(code, words) for each thing in a command that keeps its paths from being followed."""
+    problems = []
+    for var in re.findall(r"\$\{[^}]*\}|\$[A-Za-z_][A-Za-z0-9_]*", cmd):
+        if not ALLOWED_VARS.match(var):
+            problems.append(("variable:%s" % var, "the variable %s" % var))
+    if "$(" in cmd or "`" in cmd:
+        problems.append(("substitution", "a command substitution"))
+    if re.search(r"(^|\s|/)[^\s]*[*?][^\s]*", cmd):
+        problems.append(("wildcard", "a wildcard"))
+    if INLINE_PROGRAM_RE.search(cmd):
+        problems.append(("inline-program", "an inline program"))
+    return problems
+
+
+def _plugin_files(piece, one_argument):
+    """The files of the plugin that a command names."""
+    root = "${CLAUDE_PLUGIN_ROOT}/"
+    if one_argument and piece.startswith(root):
+        rest = piece[len(root):]
+        # An exec-form argument is one path, spaces and all, when it ends like a folder or a script.
+        if "${" not in rest and (rest.endswith("/") or os.path.splitext(rest)[1].lower() in SCRIPT_EXT):
+            return [rest]
+    return re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s\"']+)", piece)
+
+
 @rule("B03", "Command path can't be followed", "block", SRC_CHECKLIST,
       "Write each path in a hook or server command in full from ${CLAUDE_PLUGIN_ROOT}, with no other variable, "
       "no $( ) or backticks, no wildcard and no inline program such as python3 -c.")
 def command_paths(ctx):
-    for src, cmd, origin in declared_commands(ctx):
-        problems = []
-        for var in re.findall(r"\$\{[^}]*\}|\$[A-Za-z_][A-Za-z0-9_]*", cmd):
-            if not ALLOWED_VARS.match(var):
-                problems.append(("variable:%s" % var, "the variable %s" % var))
-        if "$(" in cmd or "`" in cmd:
-            problems.append(("substitution", "a command substitution"))
-        if re.search(r"(^|\s|/)[^\s]*[*?][^\s]*", cmd):
-            problems.append(("wildcard", "a wildcard"))
-        if INLINE_PROGRAM_RE.search(cmd):
-            problems.append(("inline-program", "an inline program"))
-        for code, p in problems:
+    for src, cmd, origin, parts in declared_commands(ctx):
+        # An exec-form hook keeps the id it had when only its command was read.
+        alone = {code for code, _ in _path_problems(parts[0])} if parts else set()
+        for code, p in _path_problems(cmd):
+            key = redact(parts[0] if code in alone else cmd)
             if origin:
                 # Held, not blocked: the checklist row names hook and server commands, and the MCP page's own
                 # headersHelper example uses a substitution.
-                yield found("%s:%s:%s" % (origin, code, redact(cmd)), "%s %s command uses %s, which the checklist "
+                yield found("%s:%s:%s" % (origin, code, key), "%s %s command uses %s, which the checklist "
                             "refuses in hook and server commands: %s" % (src, origin, p, redact(cmd)[:120]), src,
                             "hold", basis=inferred_for(origin))
             else:
-                yield found("%s:%s" % (code, redact(cmd)), "%s uses %s: %s" % (src, p, redact(cmd)[:120]), src)
+                yield found("%s:%s" % (code, key), "%s uses %s: %s" % (src, p, redact(cmd)[:120]), src)
 
 
 @rule("B04", "Command reaches above the plugin folder", "block", SRC_CHECKLIST,
@@ -154,11 +173,11 @@ def server_through_shell(ctx):
       "Keep the logic a hook or server runs in plain shell scripts that name each path as "
       "${CLAUDE_PLUGIN_ROOT}/<file>, with no launchers, installs or other variables inside them.")
 def not_followed(ctx):
-    for src, cmd, origin in declared_commands(ctx):
+    for src, cmd, origin, parts in declared_commands(ctx):
         # Finding keys of hook and server commands are as they were; the others carry where they came from.
         tag = origin + ":" if origin else ""
         basis = inferred_for(origin)
-        files = re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s\"']+)", cmd)
+        files = [f for piece in parts or [cmd] for f in _plugin_files(piece, parts is not None)]
         for f in files:
             ext = os.path.splitext(f)[1].lower()
             if f.endswith("/"):
diff --git a/submitready/rules/catalogue.py b/submitready/rules/catalogue.py
index fb07790..ac34a8f 100644
--- a/submitready/rules/catalogue.py
+++ b/submitready/rules/catalogue.py
@@ -8,7 +8,7 @@ status; "verified_effect" says what a Verified publisher gets where that differs
 every rule is listed there by name, so a new rule has none until someone decides.
 """
 from ..core.evidence import Basis
-from ..core.engine import (SRC_CHECKLIST, SRC_COMPONENTS, SRC_GIT_ATTRIBUTES, SRC_LOADING, SRC_MANIFEST, SRC_MCP,
+from ..core.engine import (SRC_CHECKLIST, SRC_COMPONENTS, SRC_GIT_ATTRIBUTES, SRC_HOOKS, SRC_LOADING, SRC_MANIFEST, SRC_MCP,
                            SRC_MODS, SRC_ORG_SYNC, SRC_VALIDATE, SRC_VERIFIED_ISSUE)
 
 READ = "2027-01-02"  # compared with the official pages and the community issue as read that day
@@ -202,6 +202,7 @@ _meta("L36", "manifest", "high", "edit", "A component path holds a backslash.",
       notes="Documented for Claude Code on macOS and Linux. What the directory does is not documented.")
 _meta("B26", "mcp", "low", "rename", "An MCP server has a name Claude Code keeps for a built-in server.", notes="The page says the reserved names include these five, so the list may be incomplete. It "
       "does not say whether a plugin's server is skipped too.")
-_meta("B27", "configuration", "high", "edit", "A headersHelper or monitor command uses a ${user_config.*} value.",
-      also=[Basis(SRC_MCP)],
-      notes="Shell-form hook commands reject these values too; no rule reports that yet.")
+_meta("B27", "configuration", "high", "edit", "A shell-form hook, headersHelper or monitor command uses a "
+      "${user_config.*} value.",
+      also=[Basis(SRC_MCP), Basis(SRC_HOOKS)],
+      notes="A hook with args is exec form, where the value is filled in, so it is not reported.")
diff --git a/submitready/rules/disclosure.py b/submitready/rules/disclosure.py
index a4b6bf9..1ee5b8b 100644
--- a/submitready/rules/disclosure.py
+++ b/submitready/rules/disclosure.py
@@ -8,7 +8,8 @@ from ..core import configs
 from ..core.engine import SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, found, mask, rule
 from ..core.evidence import Basis
 from ..core.redact import SECRET_PATTERNS
-from .readers import _code_lines, hook_entries, mcp_servers, readme_text, script_files
+from .readers import (_code_lines, helper_commands, hook_entries, inferred_for, mcp_servers, monitor_commands,
+                      readme_text, script_files)
 
 JS_EXT = {".js", ".mjs", ".cjs"}
 
@@ -135,6 +136,11 @@ def _network_hits(ctx):
     for src, event, h in hook_entries(ctx):
         if h.get("type") == "http":
             hits.append(("%s (%s HTTP hook)" % (src, event), "hook:%s" % event))
+    for kind, label, commands in (("helper", "headersHelper of server", helper_commands(ctx)),
+                                  ("monitor", "monitor", monitor_commands(ctx))):
+        for src, name, command in commands:
+            if any(p.search(command) for p in SHELL_NETWORK):
+                hits.append(("%s (%s %s)" % (src, label, name), "%s:%s" % (kind, name)))
     return hits
 
 
@@ -154,7 +160,7 @@ def network_disclosure(ctx):
     if not NETWORK_WORDS.search(prose):
         for h, tag in hits:
             yield found("undisclosed:%s" % tag, "%s uses the network and the README says nothing about it" % h,
-                        h.split(" (")[0])
+                        h.split(" (")[0], basis=inferred_for(tag))
     elif not has_hosts:
         yield found("no-hosts", "%s use the network; plugin.json has no network.hosts list (%s)"
                     % (", ".join(h for h, _ in hits[:3]), SRC_MANIFEST), ".claude-plugin/plugin.json", "note",
@@ -179,7 +185,8 @@ def unreadable_code(ctx):
 
 
 @rule("B17", "README doesn't name what the plugin runs", "warning", SRC_CHECKLIST,
-      "Give the README one line for each script, hook and server: what it runs, reads, writes and sends.")
+      "Give the README one line for each script, hook, server, monitor and headersHelper: what it runs, reads, "
+      "writes and sends.")
 def readme_disclosure(ctx):
     readme = readme_text(ctx)
     if not readme:
@@ -197,3 +204,10 @@ def readme_disclosure(ctx):
     for src, name, cfg in mcp_servers(ctx):
         if name not in readme:
             yield found("server:%s" % name, "README does not mention the server %s" % name, src)
+    # Naming a server or a script does not tell the reader that these commands run.
+    for key, commands, words, what in (
+            ("helper", helper_commands(ctx), r"(?i)headers[ _-]?helper|\bhelper (command|script)", "a headersHelper"),
+            ("monitor", monitor_commands(ctx), r"(?i)\bmonitors?\b", "a monitor")):
+        if commands and not re.search(words, readme):
+            yield found(key, "the plugin runs %s command and the README does not mention it" % what, commands[0][0],
+                        basis=Basis(SRC_CHECKLIST, "inferred", "low"))
diff --git a/submitready/rules/manifest.py b/submitready/rules/manifest.py
index 2172210..413c0f1 100644
--- a/submitready/rules/manifest.py
+++ b/submitready/rules/manifest.py
@@ -38,27 +38,71 @@ UNSPACED = re.compile("[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]")
 
 
 LIST_ITEM = re.compile(r"^( *)([-+*]|\d{1,9}[.)])( +|$)")
+QUOTE = re.compile(r"^( *)> ?")
+# A backtick fence takes no backtick after it: three of them mid-sentence are a code span.
+FENCE = re.compile(r"^ *(`{3,}(?=[^`]*$)|~{3,})")
+MAX_QUOTES = 16  # deeper nesting is read as it stands, so a file of ">" can't exhaust the stack
 RULE_LINE = re.compile(r"^ {0,3}(#{1,6}( |$)|([-*_])( *\3){2,} *$|=+ *$)")  # a heading or a thematic break
 
 
 def without_indented_code(md):
     """Markdown without its indented code blocks: four columns past the text it sits in, and not inside a
-    paragraph. The paragraphs and items of a list are indented too, and stay."""
-    kept, lists, paragraph = [], [], False  # lists: the content column of each open list item
-    for line in md.split("\n"):
-        wide = line.expandtabs(4)
+    paragraph. The paragraphs and items of a list are indented too, and stay. A block quote is read by what
+    it holds, so its quoted text stays and its quoted code goes."""
+    return _prose(md.split("\n"), 0)[0]
+
+
+def _closing(lines, start, fence):
+    """The index of the line that closes a fence opened at start, or None."""
+    end = re.compile(r"^ *%s{%d,} *$" % (fence[0], len(fence)))
+    return next((i for i in range(start + 1, len(lines)) if end.match(lines[i].expandtabs(4).rstrip())), None)
+
+
+def _prose(lines, depth):
+    """(text without code blocks and quote markers, whether a paragraph is still open at the end)."""
+    kept, quotes, lists, paragraph = [], [], [], False  # lists: the content column of each open list item
+    unclosed = {}  # fence character -> the shortest fence found to have no closing line
+    i = 0
+    while i < len(lines):
+        line = lines[i]
+        i += 1
+        wide = line.expandtabs(4).rstrip("\r")
         if not wide.strip():
             kept.append(line)
             paragraph = False
             continue
         indent = len(wide) - len(wide.lstrip(" "))
         item = LIST_ITEM.match(wide)
-        if not paragraph or item:
+        quote = QUOTE.match(wide)
+        if not paragraph or item or quote:
             while lists and indent < lists[-1]:
                 lists.pop()
         base = lists[-1] if lists else 0
         if not paragraph and indent >= base + 4:
             continue  # code
+        if quote and indent < base + 4 and depth < MAX_QUOTES:
+            held = [wide[quote.end():]]
+            while i < len(lines):
+                more = QUOTE.match(lines[i].expandtabs(4))
+                if not more or more.end(1) >= base + 4:
+                    break
+                held.append(lines[i].expandtabs(4)[more.end():])
+                i += 1
+            text, paragraph = _prose(held, depth + 1)
+            quotes.append(text)
+            kept.append("")  # an open paragraph takes the next line too, indented or not
+            continue
+        fence = FENCE.match(wide)
+        if fence and indent < base + 4:
+            mark = fence.group(1)
+            end = None if len(mark) >= unclosed.get(mark[0], len(mark) + 1) else _closing(lines, i - 1, mark)
+            if end is not None:
+                i = end + 1
+                paragraph = False
+                continue
+            unclosed[mark[0]] = min(len(mark), unclosed.get(mark[0], len(mark)))
+            if depth:
+                break  # an open fence in a quote runs to the end of the quote
         kept.append(line)
         if RULE_LINE.match(wide[base:] if indent >= base else wide):
             paragraph = False
@@ -68,7 +112,7 @@ def without_indented_code(md):
             paragraph = bool(wide[item.end():].strip())
         else:
             paragraph = True
-    return "\n".join(kept)
+    return "\n".join(kept + quotes), paragraph
 
 
 def _count(text):
@@ -86,7 +130,8 @@ def readme(ctx):
         return
     text = ctx.text(name) or ""
     fenced = strip_blocks(text)
-    prose = without_indented_code(fenced)
+    # Quotes are taken apart first, so a fence left open in one can't pair with a fence outside it.
+    prose = strip_blocks(without_indented_code(text))
     words = _count(prose)
     if words >= MIN_README_WORDS:
         visible = _count(HIDDEN.sub(" ", prose))
@@ -104,7 +149,7 @@ def readme(ctx):
         return
     if _count(fenced) >= MIN_README_WORDS:
         yield found("too-short-without-indented", "README has %d words outside code blocks and needs %d; the rest are "
-                    "in indented code blocks. How the directory counts those is not documented" % (words,
+                    "in indented or quoted code blocks. How the directory counts those is not documented" % (words,
                     MIN_README_WORDS), name, basis=Basis(SRC_CHECKLIST, "inferred", "medium"))
         return
     yield found("too-short", "README has %d words outside code blocks; it needs %d" % (words, MIN_README_WORDS), name)
diff --git a/submitready/rules/readers.py b/submitready/rules/readers.py
index b979d9f..4685d31 100644
--- a/submitready/rules/readers.py
+++ b/submitready/rules/readers.py
@@ -190,19 +190,29 @@ def inferred_for(tag, default=None):
     return Basis(SRC_CHECKLIST, "inferred", "low") if tag.split(":")[0] in EXTRA else default
 
 
+def hook_command(hook):
+    """A command hook's command with its args, as text, or None. Read as text, never run."""
+    if hook_type(hook) != "command" or not hook.get("command"):
+        return None
+    return " ".join([str(hook["command"])] + server_args(hook))
+
+
 def declared_commands(ctx):
-    """(source file, command, origin) for every command the configuration names. origin is "" for hooks and
-    servers, which the checklist names, and helper or monitor for the others."""
+    """(source file, command, origin, parts) for every command the configuration names. origin is "" for hooks
+    and servers, which the checklist names, and helper or monitor for the others. parts is the command and each
+    argument of an exec-form hook (one with args, which no shell reads), and None for everything else."""
     out = []
     for src, event, h in hook_entries(ctx):
-        if hook_type(h) == "command" and h.get("command"):
-            out.append((src, str(h["command"]), ""))
+        command = hook_command(h)
+        if command:
+            parts = None if h.get("args") is None else [str(h["command"])] + server_args(h)
+            out.append((src, command, "", parts))
     for src, name, cfg in mcp_servers(ctx):
         command = server_command(cfg)
         if command:
-            out.append((src, command, ""))
-    out += [(src, command, "helper") for src, _, command in helper_commands(ctx)]
-    out += [(src, command, "monitor") for src, _, command in monitor_commands(ctx)]
+            out.append((src, command, "", None))
+    out += [(src, command, "helper", None) for src, _, command in helper_commands(ctx)]
+    out += [(src, command, "monitor", None) for src, _, command in monitor_commands(ctx)]
     return out
 
 
@@ -232,8 +242,9 @@ def run_sources(ctx):
     where is for people; tag names the same thing in finding keys and never changes with the wording."""
     out = []
     for src, event, h in hook_entries(ctx):
-        if hook_type(h) == "command" and h.get("command"):
-            out.append(("%s (%s hook)" % (src, event), str(h["command"]), "hook:%s:%s" % (src, event)))
+        command = hook_command(h)
+        if command:
+            out.append(("%s (%s hook)" % (src, event), command, "hook:%s:%s" % (src, event)))
     for src, name, cfg in mcp_servers(ctx):
         cmd = server_command(cfg)
         if cmd:
diff --git a/submitready/rules/runtime.py b/submitready/rules/runtime.py
index 86f79fe..ae089b0 100644
--- a/submitready/rules/runtime.py
+++ b/submitready/rules/runtime.py
@@ -4,10 +4,11 @@ These are runtime failures read from the Claude Code documentation, not restrict
 directory: the checklist says nothing about them.
 """
 from ..core import configs, layout
-from ..core.engine import SRC_LOADING, SRC_MANIFEST, SRC_MCP, found, rule
+from ..core.engine import SRC_HOOKS, SRC_LOADING, SRC_MANIFEST, SRC_MCP, found, rule
 from ..core.evidence import Basis
 from ..core.redact import redact
-from .readers import declared_paths, has_servers, helper_commands, mcp_servers, monitor_commands
+from .readers import (declared_paths, has_servers, helper_commands, hook_entries, hook_type, mcp_servers,
+                      monitor_commands)
 
 MANIFEST = ".claude-plugin/plugin.json"
 # The names the MCP page gives. It says "including", so there may be others.
@@ -61,9 +62,17 @@ def reserved_names(ctx):
 
 
 @rule("B27", "Option value in a command Claude Code will not fill in", "block", SRC_MANIFEST,
-      "Keep ${user_config.*} out of headersHelper and monitor commands. For a server, put it in headers or have the "
-      "helper script read a config file. A monitor script has to get the value on its own.")
+      "Keep ${user_config.*} out of shell-form hook, headersHelper and monitor commands. A hook can take it once "
+      "it has args (exec form). For a server, put it in headers or have the helper script read a config file. A "
+      "monitor script has to get the value on its own.")
 def options_in_commands(ctx):
+    for src, event, h in hook_entries(ctx):
+        # With args the hook is exec form, where Claude Code does fill the value in.
+        if hook_type(h) == "command" and h.get("args") is None and OPTION in str(h.get("command", "")):
+            command = redact(str(h["command"]))[:80]
+            yield found("hook:%s:%s" % (event, command), "%s hook has no args and its command uses an option value; "
+                        "Claude Code fails the hook instead of running it: %s" % (event, command), src,
+                        basis=Basis(SRC_HOOKS, None, "high"))
     for src, name, command in helper_commands(ctx):
         if OPTION in command:
             yield found("helper:%s" % redact(name), "headersHelper of server %s uses an option value, which is never "
````
