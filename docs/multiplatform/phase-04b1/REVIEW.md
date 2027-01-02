---
title: Phase 4B.1 review file
summary: Independent Claude validation improvements: what changed, evidence, tests, judgement calls, remaining issues and the diffs.
keywords: [phase 4b1, review, rules]
status: final
updated: 2027-01-02
---

# Phase 4B.1 review file

Everything needed to review the phase without repository access. Branch feature/multi-platform-validation, from afb1c3b to 5619c9e (code), CI run 53264273439 passed. Rule set **2027.01.02.3** (.2 was an interim set with the same results), report schema 1.1 (unchanged), 63 rules (was 59). Nothing was merged, published, submitted or sent. Phase 4B (B01, B02) still waits for the portal probe results.

## What changed

| Q | Rule | Change | Effect | Evidence |
| - | - | - | - | - |
| 68 | L36 new | warning: a backslash in a component path | runtime | plugin loading page: rejected on macOS and Linux |
| 69 | B26 new | warning: a reserved MCP server name | runtime, inferred for plugins | MCP page |
| 70 | B27 new, command rules | headersHelper is read as a command; `${user_config.*}` in it blocks | runtime | MCP page, manifest reference |
| 71 | L21 | theme and monitor paths (experimental and top level) and command map sources: `..`, absolute, no `./` | both | manifest reference; checklist for component keys |
| 72 | B05 | sdk server blocked with the reason, also when it has a command | both | MCP page; `claude plugin validate` rejects it |
| 73 | L15 | words in indented code blocks are not counted; list content is | submission | checklist: words in code blocks don't count |
| 74 | CI | actions/checkout@v5, actions/setup-python@v6 | - | both need runner 2.327.1; ours was 2.338.2 |
| 75 | L35 new | block: a declared component path that is not in the plugin | runtime | manifest reference; `claude plugin validate` fails it |
| 78 | command rules | monitor commands are read like headersHelper | runtime for B27 | components page, manifest reference |

Pages, read 2027-01-02: [MCP](https://code.claude.com/docs/en/mcp) (passages, not the whole page), [manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference), [plugin loading](https://code.claude.com/docs/en/plugins/loading), [pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist). Every rule is now listed by name with an `effect`, shown by `rules list --format json` and the generated rule reference: submission (the directory's checks report it, as published or as publishers report; nothing is claimed about Claude Code), runtime (Claude Code does not load or run it; no directory result is published), both (B04, B05, B18, L03, L21, L25, L26) or house (L17, L31, L32). Finding reports have no new field (schema stays 1.1); the plugin's skill says which four rules are runtime-only.

Commands are read as text and never run; a test plants commands that would create a file and checks that none does.

## Unchanged

B01, B02 and B07: identical findings, ids, results and messages between the old and new code on 36 folders (the three probes, the fixtures of this phase and the repository), with and without `--verified`. The three probes report exactly what they did.

## Judgement calls to check

1. **B03 on headersHelper and monitor commands holds, it does not block.** The checklist row names hook and server commands, and the MCP page's own headersHelper example uses `$(get-token)`. B04, B09 and B10 keep their results. All findings on these two command kinds are marked inferred, confidence low.
2. **B08 holds an ordinary `node` helper,** as it does a hook or server running a non-shell file. The checklist does not name headersHelper there.
3. **A missing hooks, MCP or LSP file now draws two findings:** L32 (hold, unchanged) and L35 (block).
4. **L15 blocks** a README that reaches 40 words only through indented code, marked inferred: the directory's counting method is not documented.
5. **`effect` "submission" makes no runtime claim.** The seven "both" rules are the ones the pages read settle; others may also fail in Claude Code and have not been examined for that. L03 as "both" rests partly on our reading.
6. **B27 for a monitor rests on the documentation alone:** `claude plugin validate` 2.1.357 passes it. It does reject the headersHelper case.
7. **L21 applies the same block to theme and monitor paths,** where the source is the reference, not the checklist row.

## Tests

| Run | Result |
| - | - |
| Windows, Python 3.14 | 505 tests, OK, 6 skipped |
| CI, Python 3.11 and 3.13, ubuntu-26.04 | 505 tests each, OK, 3 skipped; no Node.js annotation |
| Self-check with `--verified` | exit 0; word-check warnings only, plus the icon field |
| Old and new code on 95 installed plugins | no difference at all |

The 95 plugins triggered no new rule, so that run shows no new false positive on them, not that the new rules were exercised. New tests are in `tests/test_phase4b1.py` (positive and negative cases per change) and `tests/test_rule_examples.py` (a pass and a fail per new rule). No test was removed and no golden file changed. Coverage was not measured with a tool. Path fixtures were cross-checked with `claude plugin validate`: it failed every one SubmitReady blocks, and passed the backslash case on Windows.

## Lite checklists (Q41, Q42)

Compared with the published checklist, and updated as 0.1.1 on the **local branch `lite-checklists`** (commit 8cc8d3f, from `directory`). It is **not pushed** and must not be merged into `directory` while the submission from that branch is being decided, because a new commit there replaces the version under review. Rules B18-B20 and docs/submission.md are kept.

Corrected to match the page: .ico is held; a name that only breaks the pattern warns; an unused link warns; the file size, binary file, MCP type, bundle, launcher, hooks file and front matter rows. Added: writing systems, forks, pinned packages. Portal and community observations are kept and labelled (ICO stays on the reported accepted list), and a new page lists each disagreement, including .ico, lockfiles and mods. Both validators pass; the only SubmitReady warnings are three word-check ones on file names the old text already had. Lite does not include this phase's runtime checks.

## OpenAI inquiry (Q37) and distribution (Q38, Q39)

The inquiry draft covers the eight points. It holds personal details, so it is kept out of this public repository, in the untracked `_livetest/` folder, and has not been sent. The distribution strategy is recorded in `06-IMPLEMENTATION-ROADMAP.md`.

## Requirement trace

| Requirement | Status | Evidence |
| - | - | - |
| Q68-Q73, Q75, Q78 | Done | tables above; test_phase4b1 |
| Q74, runner checked first | Done | release notes and run log; CI green |
| Commands never executed | Done | NeverRunTest |
| Runtime told apart from submission | Done, with call 5 | `effect`; finding texts; the skill |
| Path checks on all component types | Done | MissingPathTest.test_every_kind_of_component_path |
| Absent undeclared default folders not blocked | Done | test_absent_default_folders_that_nobody_named_are_fine |
| Code blocks told from list content | Done | IndentedCodeTest; block quotes are not parsed |
| B01, B02, B07 preserved | Done | comparison above |
| Own ruleset version, fixtures, sources, metadata | Done | 2027.01.02.3; catalogue.py |
| Q37 draft, not sent | Done | kept local |
| Q38, Q39 recorded | Done | roadmap |
| Q41, Q42 | Done, not pushed | diff below |
| Suite, CI, commit, push, one REVIEW.md | Done | this file |
| No merge, publish or submit; stop | Done | - |

## Remaining issues

- **Shell-form hook commands also reject `${user_config.*}`** and no rule says so: still a false pass. Not approved for this phase.
- **Exec-form hooks:** the command rules read a hook's `command`, not its `args`. This predates the phase.
- B15 and B17 do not look at headersHelper or monitor commands.
- The reserved-name list may be incomplete: the page says "including".
- Block quotes are not parsed by L15.
- Waiting on the portal: B01, B02 and the B07 question (a local server that runs no plugin file). The portal report is due for a fresh look on 2027-01-30.
- The MCP page was not read whole.

## Lite diff (local branch, not pushed)

~~~~diff
diff --git a/submitready-lite/.claude-plugin/plugin.json b/submitready-lite/.claude-plugin/plugin.json
index 93143a7..ea07efc 100644
--- a/submitready-lite/.claude-plugin/plugin.json
+++ b/submitready-lite/.claude-plugin/plugin.json
@@ -1,7 +1,7 @@
 {
   "name": "submitready-lite",
   "displayName": "SubmitReady Lite",
-  "version": "0.1.0",
+  "version": "0.1.1",
   "description": "Check a Claude plugin against the plugin directory's submission rules before you submit it: Claude reads the files, follows written checklists and lists what would block, be refused or be held. Text-only edition of SubmitReady, without scripts.",
   "author": {
     "name": "Byterive",
diff --git a/submitready-lite/README.md b/submitready-lite/README.md
index 44c98fb..6cb4433 100644
--- a/submitready-lite/README.md
+++ b/submitready-lite/README.md
@@ -6,7 +6,7 @@ This is the text-only edition of SubmitReady. It has no scripts and no hooks: Cl
 
 Made by [Byterive](https://byterive.com).
 
-Version 0.1.0 · MIT · Made for Claude Code
+Version 0.1.1 · MIT · Made for Claude Code
 
 ## Use it
 
@@ -30,6 +30,6 @@ Run `/submitready-lite:check` in your plugin's folder, or ask "is my plugin read
 
 ## Limits
 
-The checklists come from the published pre-submission checklist and from reports the portal's Validate button showed on 31 December 2026. A review can miss things. Validate in the developer portal has the final word, and the security scan after you submit is not covered.
+The checklists come from the published pre-submission checklist, compared on 2 January 2027, and from reports the portal's Validate button showed on 31 December 2026. Where they disagree, the skill's sources page says so. A review can miss things. Validate in the developer portal has the final word, and the security scan after you submit is not covered.
 
 Independent project by Byterive. Not affiliated with or endorsed by Anthropic.
diff --git a/submitready-lite/skills/plugin-preflight/SKILL.md b/submitready-lite/skills/plugin-preflight/SKILL.md
index ceda255..ac18ba4 100644
--- a/submitready-lite/skills/plugin-preflight/SKILL.md
+++ b/submitready-lite/skills/plugin-preflight/SKILL.md
@@ -12,7 +12,7 @@ You check a plugin by reading it. Change nothing unless the person asks.
 1. Find the plugin folder: it holds the .claude-plugin folder with plugin.json. If a repository holds several plugins, ask which one.
 2. Ask whether their organization has Verified status, unless they said.
 3. List every file in the folder, hidden ones included. In a Git repository, ignored files don't count.
-4. Read plugin.json and the README, then go through the three checklists, one at a time: [files](files.md), [manifest and listing](manifest.md), [behaviour](behaviour.md).
+4. Read plugin.json and the README, then go through the three checklists, one at a time: [files](files.md), [manifest and listing](manifest.md), [behaviour](behaviour.md). [Sources](sources.md) says what each check rests on and where the sources disagree.
 5. Report a table: result, finding, file, fix. Order it: Validation stops, Blocks, Will be refused, Held for review, Warning, Note.
 6. Then list, under "Not checked", everything you couldn't confirm. Say that Validate in the developer portal has the final word.
 
diff --git a/submitready-lite/skills/plugin-preflight/behaviour.md b/submitready-lite/skills/plugin-preflight/behaviour.md
index 8af57e0..462fa1a 100644
--- a/submitready-lite/skills/plugin-preflight/behaviour.md
+++ b/submitready-lite/skills/plugin-preflight/behaviour.md
@@ -5,17 +5,20 @@ Read hooks, server settings, skills, commands and scripts for these.
 | Check | Result |
 |---|---|
 | Command hooks, or local MCP servers, without Verified status (reported by plugin authors, not on the published checklist) | Blocks |
+| A package from a registry, even at an exact version, with Verified status | Held for review |
 | A command path that isn't written in full from the plugin root, or uses substitutions, wildcards or inline programs | Blocks |
 | A command that reaches above the plugin folder | Blocks |
-| MCP settings that can't be read, or a remote server address that isn't secure | Blocks |
-| A package launcher without an exact version | Blocks |
+| MCP settings that can't be read, a remote server of a type other than http, sse or ws, or an address that isn't secure | Blocks |
+| A package launcher without an exact version, or Python started from a registry version instead of a lockfile | Blocks |
 | Installing or cloning code in a way the directory can't check | Will be refused |
-| A dependency install from a lockfile | Held for review |
+| A dependency install from a lockfile | Held for review (authors report it refused without Verified status) |
+| A hooks module (a mod) without Verified status (authors report it refused; the checklist accepts it) | Warning |
 | A settings file that changes where packages come from | Held, or Blocks beside a launcher |
-| A server given as a bundle file, started through a shell or a package script, or a script that runs other code | Held for review |
+| A server given as a bundle file | Held for review; Blocks when fetched from a web address |
+| A server started through a shell or a package script instead of a file in the plugin, or a script that runs other code | Held for review |
 | A real key, token or password in any file | Blocks |
 | A credential read from the user's machine and sent or passed to a server | Held, Blocks for a web hook |
-| A hooks file that isn't valid, or a web hook without a secure address | Blocks |
+| A hooks file without a hooks object or a modules list, with an unknown event or hook type, or a web hook without a secure address | Blocks |
 | A server setting that changes the search path or how packages run | Warning |
 | Skills that pre-approve more than reading tools, beside a dependency install | Blocks |
 | Network use the README doesn't mention | Warning |
diff --git a/submitready-lite/skills/plugin-preflight/files.md b/submitready-lite/skills/plugin-preflight/files.md
index ba9ff8b..8b6e3cf 100644
--- a/submitready-lite/skills/plugin-preflight/files.md
+++ b/submitready-lite/skills/plugin-preflight/files.md
@@ -2,9 +2,9 @@
 
 ## Without Verified status (Blocks)
 
-Skip this section for a Verified organization. From a portal report, not the published checklist.
+Skip this section for a Verified organization. Seen in a portal report, not in the published checklist (see [sources](sources.md)).
 
-- Only Markdown, text, JSON, YAML and PNG, JPEG, GIF, WebP or ICO images are accepted. Any script or program file blocks, whatever its name, including web page, stylesheet and source code files.
+- Only Markdown, text, JSON, YAML and PNG, JPEG, GIF, WebP or ICO images are on the accepted list. An ICO image is still held for everyone by the published checklist (see [sources](sources.md)). Any script or program file blocks, whatever its name, including web page, stylesheet and source code files.
 - A file whose first line marks it as a script (a hash sign and an exclamation mark) blocks.
 - Package manager lists and settings block, such as package.json, a requirements list, pyproject.toml or a lockfile. So do build files such as a Makefile, a Dockerfile or a compose file.
 - Instruction files named CLAUDE or AGENTS (any capitals) block. Put instructions in skills.
@@ -22,15 +22,17 @@ Skip this section for a Verified organization. From a portal report, not the pub
 |---|---|
 | A top-level folder named bin | Blocks |
 | macOS or Windows system files and folders | Blocks |
-| Symbolic links, submodules, Git LFS pointers | Blocks |
+| Symbolic links, submodules, Git LFS pointers that the plugin loads | Blocks |
+| The same, where the plugin never loads them | Warning |
 | File names Windows can't keep, or names differing only by capitals | Validation stops |
 | Folder names on the plugin path with characters other than letters, digits, dot, hyphen, underscore | Validation stops |
 | Git attributes that leave out, rewrite or filter files | Validation stops |
 | A file over 5 MiB, or a very large repository | Validation stops |
-| A text file over 256 KiB, more than 512 files, or other binary files | Held for review |
+| A file that is not an image or font and is 256 KiB or larger, or more than 512 files | Held for review |
+| Any other binary file, such as an .ico, PDF or ZIP file or a compiled program | Held for review |
 | README missing, or under 40 words outside code blocks | Blocks |
 | No licence file and no license field | Blocks |
-| An image or font file whose name appears in code, commands, scripts or settings | Will be refused (Held with Verified status) |
+| An image or font file named by a command, hook or script, or written in backticks or a code block | Held for review; Will be refused without Verified status (the two sources disagree) |
 | Minified or packed code | Held for review |
 
 Sizes are often not visible to you. List any size check you couldn't confirm.
diff --git a/submitready-lite/skills/plugin-preflight/manifest.md b/submitready-lite/skills/plugin-preflight/manifest.md
index 2e5e190..b26e3f5 100644
--- a/submitready-lite/skills/plugin-preflight/manifest.md
+++ b/submitready-lite/skills/plugin-preflight/manifest.md
@@ -3,18 +3,22 @@
 | Check | Result |
 |---|---|
 | plugin.json missing or not valid JSON | Blocks |
-| Name not lowercase letters, digits and hyphens, up to 64 characters; or a reserved word such as claude, anthropic, official, plugin, mcp or test | Blocks |
+| Name with characters outside ASCII | Blocks |
+| Name that otherwise breaks the pattern of lowercase letters, digits and hyphens, up to 64 characters, such as capitals | Warning |
+| A reserved word such as claude, anthropic, official, plugin, mcp or test as the whole name, a marketplace name reserved for Anthropic, or a name presenting the plugin as official | Blocks |
 | A name made only of generic words | Held for review |
-| Look-alike or invisible characters in the display name or author | Blocks |
+| Display name or author name that mixes writing systems, or holds look-alike or invisible characters | Blocks |
+| A forked plugin that keeps the upstream name | Held for review |
 | A component key misspelled, or placed inside the experimental object | Blocks |
 | A component path that climbs out of the plugin | Blocks |
 | Wrong capitals in component folder or file names | Blocks |
 | Front matter in a skill, command or agent that can't be read, or a description that isn't text | Blocks |
+| A skill, command or agent with no front matter or no description | Warning |
 | description, author or version not set | Warning |
 | A listing link that isn't https | Warning |
 | The hooks file also named in plugin.json | Warning |
-| A field Claude Code doesn't know; listing-only fields such as the support and privacy links are reported too | Warning |
-| An icon field (the directory reads it, Claude Code ignores it) | Warning |
+| A field Claude Code doesn't know; listing-only fields such as the support and privacy links are reported too (seen in the portal, not on the checklist) | Warning |
+| An icon field (the reference lists it for the listing; plugin authors report the portal flagging it) | Warning |
 
 ## Icon
 
diff --git a/submitready-lite/skills/plugin-preflight/sources.md b/submitready-lite/skills/plugin-preflight/sources.md
new file mode 100644
index 0000000..aee77d3
--- /dev/null
+++ b/submitready-lite/skills/plugin-preflight/sources.md
@@ -0,0 +1,22 @@
+# Where the checks come from
+
+Compared on 2 January 2027. Three kinds of evidence, strongest first:
+
+1. **Published:** the [pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist) and the plugins reference.
+2. **Portal report:** what the portal's Validate button showed one organization without Verified status on 31 December 2026. It has not been seen again since.
+3. **Authors' reports:** what other plugin authors say the portal told them. Nobody here has seen it.
+
+A row without a note rests on the published checklist. Say in the report which kind a finding rests on.
+
+## Where sources disagree
+
+| Subject | Published | Seen or reported | What to report |
+|---|---|---|---|
+| Script, program and build files without Verified status | Not refused | Portal report: refused | Blocks, and say it comes from a portal report |
+| Package list files and lockfiles without Verified status | A lockfile install is held for review | Portal report: the files are refused. Authors' reports: a lockfile install is refused | Blocks, and say the published checklist says held |
+| An .ico image | Held for review, for everyone | Authors' reports quoting the portal: ICO is among the accepted images without Verified status | Held, and say the reports differ |
+| Hooks modules (mods) without Verified status | Accepted in the hooks file | Authors' reports: refused | Warning |
+| Instruction files named CLAUDE or AGENTS without Verified status | Not mentioned | Portal report: refused | Blocks, and say it comes from a portal report |
+| An image or font named in code | Held for review | Portal report: refused without Verified status | Both, by status |
+| Command hooks and local MCP servers without Verified status | A local server that does not run a plugin file is held; command hooks are not refused | Authors' reports: refused | Blocks, and say it is reported, not published |
+| The icon field, and where the icon file goes | The reference lists the field | Authors' reports: flagged | Warning |
~~~~

## Code diff (afb1c3b to 5619c9e)

~~~~diff
diff --git a/.github/workflows/tests.yml b/.github/workflows/tests.yml
index 10b6ff1..ed54e32 100644
--- a/.github/workflows/tests.yml
+++ b/.github/workflows/tests.yml
@@ -14,8 +14,8 @@ jobs:
       matrix:
         python: ["3.11", "3.13"]
     steps:
-      - uses: actions/checkout@v4
-      - uses: actions/setup-python@v5
+      - uses: actions/checkout@v5
+      - uses: actions/setup-python@v6
         with:
           python-version: ${{ matrix.python }}
       - name: Unit tests
diff --git a/CHANGELOG.md b/CHANGELOG.md
index b5f2138..515c6ce 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -2,6 +2,10 @@
 
 ## 0.1.0 (unreleased)
 
+- Claude rule changes (rule set 2027.01.02.3): missing component paths, theme
+  and monitor path forms, backslashes, reserved server names, sdk servers,
+  headersHelper and monitor commands, and indented code in the README. Each
+  rule says whether the directory or Claude Code is what fails.
 - Claude rule changes (rule set 2027.01.02.1): fewer false positives in links,
   names, README counting, bundle paths, server environment and manifest fields;
   more Git attributes that rewrite files; six provisional warnings (B22 to B25,
diff --git a/README.md b/README.md
index d6a492d..f129e1e 100644
--- a/README.md
+++ b/README.md
@@ -14,6 +14,9 @@ files, README length, licence, the listing icon, name rules, hooks, local
 servers, package launchers, credentials and network use the README doesn't
 mention.
 
+It also reports things Claude Code itself will not load or run, such as a
+component path that is not there, and says which kind each rule is.
+
 ## Use it
 
 Install the plugin and ask Claude something like "is my plugin ready to submit?"
@@ -125,6 +128,7 @@ being checked.
 - **submitready/rules/packages.py:** launchers, installs and package sources.
 - **submitready/rules/disclosure.py:** credentials, network use, readable code and what the README names.
 - **submitready/rules/advisory.py:** provisional warnings that rest on community reports or policy text.
+- **submitready/rules/runtime.py:** what Claude Code itself will not load or run, whatever the directory says.
 - **submitready/rules/readers.py** and **common.py:** what the rules share.
 - **submitready/rules/restricted.py:** files the directory accepts only from Verified organizations.
 - **submitready/rules/config.py:** hook file, server environment, tool-approval, manifest field and policy text rules.
diff --git a/docs/migration.md b/docs/migration.md
index 6e31721..9f6ce11 100644
--- a/docs/migration.md
+++ b/docs/migration.md
@@ -8,6 +8,35 @@ updated: 2027-01-02
 
 # Migration
 
+## Rule set 2027.01.02.3
+
+Coming from 2027.01.02.1 (2027.01.02.2 was an interim set on the development branch with the same results). The report schema stays 1.1. 63 rules (was 59). Finding ids of findings that are still reported do not change, except B05's finding for an sdk server.
+
+### A run can now exit higher
+
+| Rule | Now | Case |
+| - | - | - |
+| L35 | 2 | plugin.json names a component path that is not in the plugin (a default folder nobody named may be absent) |
+| L21 | 2 | an experimental or top-level themes or monitors path, or a command map source, climbs out, is absolute or does not start with ./ |
+| B27 | 2 | a headersHelper or monitor command uses a ${user_config.*} value |
+| L15 | 2 | a README reaches 40 words only by counting indented code blocks |
+| B03, B04, B08, B09, B10 | as the rule, B03 held | the command rules now read headersHelper and monitor commands; these findings are marked inferred |
+| any command rule | 4 | a headersHelper, monitor command or monitors file that cannot be read |
+
+### A run can now report more, at the same exit code
+
+| Rule | What |
+| - | - |
+| L36 | warning: a backslash in a component path |
+| B26 | warning: a reserved MCP server name |
+| B12, B24 | headersHelper and monitor commands count |
+
+### Changed findings
+
+B05 now says that a plugin cannot declare an `sdk` server. Its key is `sdk:<name>`, so an id saved for that server changes. An sdk entry that also has a command was not reported by B05 before.
+
+`submitready rules list --format json` and `list_rules()` give each rule an `effect`: `submission` (the directory's checks report it, as published or as publishers report; nothing is claimed about Claude Code), `runtime` (Claude Code does not load or run it; no directory result is published), `both` (the pages read say both) or `house` (SubmitReady's own check).
+
 ## Rule set 2027.01.02.1
 
 Coming from schema 1.0 ids: migrate through rule set 2027.01.02 first (see below). This release rewords L09 and L15 messages, so matching a 1.0 report straight against a newer one leaves those unmatched.
diff --git a/docs/python-api.md b/docs/python-api.md
index 72393c8..55a3ed1 100644
--- a/docs/python-api.md
+++ b/docs/python-api.md
@@ -41,7 +41,7 @@ Nothing is printed, nothing asks a question, and the plugin is never changed or
 
 ## Other functions
 
-- `list_rules()`: every rule with its severity, category, description, confidence, evidence, notes, conflicts, last verified date, fix and remediation.
+- `list_rules()`: every rule with its severity, category, effect (submission, runtime, both or house), description, confidence, evidence, notes, conflicts, last verified date, fix and remediation.
 - `versions()`: schema, tool and rule-set versions, and the targets.
 - `report_schema()`: the JSON Schema.
 - `TARGETS`: `("claude",)`.
diff --git a/scripts/gen_docs.py b/scripts/gen_docs.py
index 8452029..eb387bb 100644
--- a/scripts/gen_docs.py
+++ b/scripts/gen_docs.py
@@ -28,11 +28,11 @@ def rule_reference():
              % contract.RULESET_VERSION, "",
              "%d rules. Confidence: %s." % (len(rules), ", ".join("%s %d" % (k, counts[k])
                                                                   for k in evidence.CONFIDENCE)), "",
-             "| ID | Result | Category | Confidence | Publisher | Evidence (source: type) | Verified | Automatic fix |",
-             "| - | - | - | - | - | - | - | - |"]
+             "| ID | Result | Category | Effect | Confidence | Publisher | Evidence (source: type) | Verified | Automatic fix |",
+             "| - | - | - | - | - | - | - | - | - |"]
     for r in rules:
-        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
-            r["id"], engine.LABELS[r["severity"]], r["category"], r["confidence"], r["publisher_level"],
+        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
+            r["id"], engine.LABELS[r["severity"]], r["category"], r["effect"], r["confidence"], r["publisher_level"],
             ", ".join("%s: %s" % (e["source_id"], e["type"]) for e in r["evidence"]), r["last_verified"],
             r["remediation"]["automatic"]))
     lines += ["", "## Descriptions, fixes, conflicts and limits", ""]
diff --git a/skills/plugin-preflight/SKILL.md b/skills/plugin-preflight/SKILL.md
index 45d99a8..f80b5e7 100644
--- a/skills/plugin-preflight/SKILL.md
+++ b/skills/plugin-preflight/SKILL.md
@@ -51,6 +51,7 @@ them. The checker only reads the plugin. It never changes the original folder.
 - Without Verified status the portal doesn't accept scripts, programs and some other files (L28).
   That comes from a portal report, not the published checklist, and SubmitReady checks only part of it.
 - Holds from rules L31 and L32 are SubmitReady's own, not the directory's. Say so.
+- Findings from rules L35, L36, B26 and B27 are things Claude Code itself will not load or run, not published directory restrictions. Say so.
 - Environment files such as `.env` are never opened. Don't open one yourself to
   fill the gap; ask the person to check it.
 - Credentials are masked in the report. Never print a full credential, and tell
diff --git a/submitready/api.py b/submitready/api.py
index 4384ca6..5668b9c 100644
--- a/submitready/api.py
+++ b/submitready/api.py
@@ -177,7 +177,7 @@ def list_rules():
             "remediation": {"action": meta.get("action", "review"), "automatic": meta.get("automatic", "no")},
             "platform": first.platform if first.platform != "submitready" else "claude",
             "category": meta.get("category"), "description": meta.get("description"),
-            "publisher_level": meta.get("publisher"),
+            "publisher_level": meta.get("publisher"), "effect": meta.get("effect"),
             "verified_publisher_effect": meta.get("verified_effect") or None, "manifest_versions": meta.get("manifest_versions"),
             "confidence": r.confidence,
             "evidence": [{"source_id": evidence.source(x.source).id, "type": evidence.kind_of(x),
diff --git a/submitready/core/contract.py b/submitready/core/contract.py
index 7caebcb..dd703f9 100644
--- a/submitready/core/contract.py
+++ b/submitready/core/contract.py
@@ -10,7 +10,7 @@ from .. import __version__
 from .redact import redact
 
 SCHEMA_VERSION = "1.1"
-RULESET_VERSION = "2027.01.02.1"
+RULESET_VERSION = "2027.01.02.3"
 
 # "passed" means the local checks passed. It says nothing about the publisher or the review.
 BY_EXIT_CODE = {0: "passed", 1: "held", 2: "blocked", 3: "not_run", 4: "incomplete"}
diff --git a/submitready/core/evidence.py b/submitready/core/evidence.py
index 1ce7bd9..a0ed32e 100644
--- a/submitready/core/evidence.py
+++ b/submitready/core/evidence.py
@@ -97,12 +97,14 @@ def link_dict(link, freshness):
 
 
 FIELDS = ("category", "description", "confidence", "verified", "action", "automatic", "publisher",
-          "manifest_versions", "passing_test", "failing_test")
+          "manifest_versions", "passing_test", "failing_test", "effect")
 CATEGORIES = ("layout", "manifest", "documentation", "files", "hooks", "mcp", "packages", "credentials",
               "disclosure", "policy", "configuration")
 ACTION_WORDS = ("add", "edit", "remove", "move", "rename", "replace", "review")
 AUTOMATIC_WORDS = ("yes", "conditional", "no")
 PUBLISHERS = ("all", "not_verified")
+# What goes wrong. The catalogue defines each word.
+EFFECTS = ("submission", "runtime", "both", "house")
 
 
 def metadata_problems(rules):
@@ -117,7 +119,8 @@ def metadata_problems(rules):
             if not meta.get(field):
                 problems.append("%s has no %s" % (r.id, field))
         for field, allowed in (("category", CATEGORIES), ("confidence", CONFIDENCE), ("action", ACTION_WORDS),
-                               ("automatic", AUTOMATIC_WORDS), ("publisher", PUBLISHERS)):
+                               ("automatic", AUTOMATIC_WORDS), ("publisher", PUBLISHERS),
+                               ("effect", EFFECTS)):
             if meta.get(field) and meta[field] not in allowed:
                 problems.append("%s has an unknown %s: %s" % (r.id, field, meta[field]))
         for link in r.links():
diff --git a/submitready/rules/__init__.py b/submitready/rules/__init__.py
index f230432..afe1d82 100644
--- a/submitready/rules/__init__.py
+++ b/submitready/rules/__init__.py
@@ -6,7 +6,7 @@ from .catalogue import META
 
 engine.CATALOGUE.update(META)
 
-MODULES = ("layout", "manifest", "components", "behaviour", "packages", "disclosure", "restricted", "config", "advisory", "inputs")
+MODULES = ("layout", "manifest", "components", "behaviour", "packages", "disclosure", "restricted", "config", "advisory", "inputs", "runtime")
 
 
 def load():
diff --git a/submitready/rules/behaviour.py b/submitready/rules/behaviour.py
index 9ef0d1d..88e5f7a 100644
--- a/submitready/rules/behaviour.py
+++ b/submitready/rules/behaviour.py
@@ -7,13 +7,13 @@ import os
 import posixpath
 import re
 
-from ..core.engine import SRC_CHECKLIST, SRC_VERIFIED_ISSUE, found, rule
+from ..core.engine import SRC_CHECKLIST, SRC_MCP, SRC_VERIFIED_ISSUE, found, rule
 from ..core.evidence import Basis
 from ..core.redact import redact
 # The readers are also importable from here, where they used to be defined.
 from .readers import (HOOK_TYPES, LOCKFILES, SCRIPT_EXT, SHELL_EXT, _code_lines, _run_text, bang_lines, has_servers,
                       hook_entries, hook_type, mcp_servers, readme_text, run_sources, script_files, server_args,
-                      server_command)
+                      server_command, declared_commands, inferred_for)
 from .packages import INSTALL_RE, LAUNCHER_RE
 
 INLINE_PROGRAM_RE = re.compile(r"\b(python3?|node|bash|sh|zsh|perl|ruby|deno|bun)\s+(-c|-e|--eval)\b")
@@ -54,15 +54,7 @@ def local_servers(ctx):
       "Write each path in a hook or server command in full from ${CLAUDE_PLUGIN_ROOT}, with no other variable, "
       "no $( ) or backticks, no wildcard and no inline program such as python3 -c.")
 def command_paths(ctx):
-    commands = []
-    for src, event, h in hook_entries(ctx):
-        if hook_type(h) == "command" and h.get("command"):
-            commands.append((src, str(h["command"])))
-    for src, name, cfg in mcp_servers(ctx):
-        cmd = server_command(cfg)
-        if cmd:
-            commands.append((src, cmd))
-    for src, cmd in commands:
+    for src, cmd, origin in declared_commands(ctx):
         problems = []
         for var in re.findall(r"\$\{[^}]*\}|\$[A-Za-z_][A-Za-z0-9_]*", cmd):
             if not ALLOWED_VARS.match(var):
@@ -74,7 +66,14 @@ def command_paths(ctx):
         if INLINE_PROGRAM_RE.search(cmd):
             problems.append(("inline-program", "an inline program"))
         for code, p in problems:
-            yield found("%s:%s" % (code, redact(cmd)), "%s uses %s: %s" % (src, p, redact(cmd)[:120]), src)
+            if origin:
+                # Held, not blocked: the checklist row names hook and server commands, and the MCP page's own
+                # headersHelper example uses a substitution.
+                yield found("%s:%s:%s" % (origin, code, redact(cmd)), "%s %s command uses %s, which the checklist "
+                            "refuses in hook and server commands: %s" % (src, origin, p, redact(cmd)[:120]), src,
+                            "hold", basis=inferred_for(origin))
+            else:
+                yield found("%s:%s" % (code, redact(cmd)), "%s uses %s: %s" % (src, p, redact(cmd)[:120]), src)
 
 
 @rule("B04", "Command reaches above the plugin folder", "block", SRC_CHECKLIST,
@@ -83,7 +82,8 @@ def climbs_out(ctx):
     pat = re.compile(r"\$\{?CLAUDE_PLUGIN_ROOT\}?/(\.\./|[^\s\"']*/\.\./\.\./)")
     for where, text, tag in run_sources(ctx):
         if pat.search(text):
-            yield found(tag, "%s reaches above ${CLAUDE_PLUGIN_ROOT}" % where, where.split(" (")[0])
+            yield found(tag, "%s reaches above ${CLAUDE_PLUGIN_ROOT}" % where, where.split(" (")[0],
+                        basis=inferred_for(tag))
 
 
 @rule("B05", "MCP server configuration", "block", SRC_CHECKLIST,
@@ -101,6 +101,11 @@ def mcp_config(ctx):
             continue
         if "bundle" in cfg:
             continue
+        if cfg.get("type") == "sdk":
+            yield found("sdk:%s" % name, 'server %s has type "sdk", which only an SDK host application can register; '
+                        "a plugin cannot declare it and Claude Code skips it" % name, src,
+                        basis=Basis(SRC_MCP, None, "high"))
+            continue
         if "command" in cfg:
             continue
         url = cfg.get("url")
@@ -149,22 +154,19 @@ def server_through_shell(ctx):
       "Keep the logic a hook or server runs in plain shell scripts that name each path as "
       "${CLAUDE_PLUGIN_ROOT}/<file>, with no launchers, installs or other variables inside them.")
 def not_followed(ctx):
-    commands = []
-    for src, event, h in hook_entries(ctx):
-        if hook_type(h) == "command" and h.get("command"):
-            commands.append((src, str(h["command"])))
-    for src, name, cfg in mcp_servers(ctx):
-        cmd = server_command(cfg)
-        if cmd:
-            commands.append((src, cmd))
-    for src, cmd in commands:
+    for src, cmd, origin in declared_commands(ctx):
+        # Finding keys of hook and server commands are as they were; the others carry where they came from.
+        tag = origin + ":" if origin else ""
+        basis = inferred_for(origin)
         files = re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s\"']+)", cmd)
         for f in files:
             ext = os.path.splitext(f)[1].lower()
             if f.endswith("/"):
-                yield found("folder:%s" % f, "%s passes a whole folder (%s) to a program" % (src, f), src)
+                yield found("%sfolder:%s" % (tag, f), "%s passes a whole folder (%s) to a program" % (src, f), src,
+                            basis=basis)
             elif ext not in SHELL_EXT:
-                yield found("not-shell:%s" % f, "%s runs %s, which isn't a shell script" % (src, f), src)
+                yield found("%snot-shell:%s" % (tag, f), "%s runs %s, which isn't a shell script" % (src, f), src,
+                            basis=basis)
             else:
                 if ctx.required(posixpath.normpath(f)) is None:
                     continue
@@ -173,6 +175,6 @@ def not_followed(ctx):
                     continue
                 body = _code_lines(text)
                 if LAUNCHER_RE.search(body) or INSTALL_RE.search(body):
-                    yield found("launcher-inside", "%s runs a launcher or install" % f, f)
+                    yield found(tag + "launcher-inside", "%s runs a launcher or install" % f, f, basis=basis)
                 elif re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}/[^\s\"']+", body):
-                    yield found("calls-a-file", "%s runs another file in the plugin" % f, f)
+                    yield found(tag + "calls-a-file", "%s runs another file in the plugin" % f, f, basis=basis)
diff --git a/submitready/rules/catalogue.py b/submitready/rules/catalogue.py
index 47dce84..fb07790 100644
--- a/submitready/rules/catalogue.py
+++ b/submitready/rules/catalogue.py
@@ -4,7 +4,8 @@ The id, title, result, first source and fix step stay with the rule's check. Eve
 "also" adds evidence beside the first source. "conflicts" says how sources disagree, goes with a link
 marked as disagreeing, and rules out high confidence. "verified" is the day the rule was last compared
 with its sources. "publisher" is not_verified where the result is only for publishers without Verified
-status; "verified_effect" says what a Verified publisher gets where that differs.
+status; "verified_effect" says what a Verified publisher gets where that differs. "effect" comes from EFFECT_OF below;
+every rule is listed there by name, so a new rule has none until someone decides.
 """
 from ..core.evidence import Basis
 from ..core.engine import (SRC_CHECKLIST, SRC_COMPONENTS, SRC_GIT_ATTRIBUTES, SRC_LOADING, SRC_MANIFEST, SRC_MCP,
@@ -14,6 +15,18 @@ READ = "2027-01-02"  # compared with the official pages and the community issue
 SEEN = "2026-12-31"  # rests on the portal report of that day, not seen again since
 META = {}
 
+# What goes wrong. submission: the directory's checks report it, as published or as publishers report; nothing is
+# claimed about Claude Code. runtime: Claude Code does not load or run it, and no directory result is published.
+# both: the pages read say both. house: SubmitReady's own check.
+EFFECT_OF = {rule_id: effect for effect, ids in (
+    ("runtime", "B26 B27 L35 L36"),
+    ("both", "B04 B05 B18 L03 L21 L25 L26"),
+    ("house", "L17 L31 L32"),
+    ("submission", "B01 B02 B03 B06 B07 B08 B09 B10 B11 B12 B13 B14 B15 B16 B17 B19 B20 B21 B22 B23 B24 B25 "
+                   "L01 L02 L04 L05 L06 L07 L08 L09 L10 L11 L12 L13 L14 L15 L16 L18 L19 L20 L22 L23 L24 L27 L28 "
+                   "L29 L30 L33 L34"),
+) for rule_id in ids.split()}
+
 
 def _meta(rule_id, category, confidence, action, description, automatic="no", also=(), conflicts="", notes="",
           publisher="all", verified=READ, verified_effect=""):
@@ -21,7 +34,7 @@ def _meta(rule_id, category, confidence, action, description, automatic="no", al
     META[rule_id] = {"category": category, "confidence": confidence, "action": action, "description": description,
                      "automatic": automatic, "also": tuple(also), "conflicts": conflicts, "notes": notes,
                      "publisher": publisher, "verified": verified, "verified_effect": verified_effect,
-                     "manifest_versions": "any",
+                     "manifest_versions": "any", "effect": EFFECT_OF.get(rule_id),
                      "passing_test": example + "passes", "failing_test": example + "fails"}
 
 
@@ -62,7 +75,8 @@ _meta("L14", "files", "high", "remove", "A file is not text, a whole PNG, JPEG,
 _meta("L15", "documentation", "medium", "edit", "There is no README of at least 40 words outside code blocks.",
       notes="Inline code counts: the checklist leaves out only code blocks. Comments and link addresses are counted, and "
             "a README that reaches 40 only with them gets a warning. Japanese or Chinese text without spaces that "
-            "would pass at two characters a word is held, because the counting method is not documented.")
+            "would pass at two characters a word is held, because the counting method is not documented. Indented code "
+            "blocks are left out as Markdown defines them; list content is counted. Block quotes are not parsed.")
 _meta("L16", "documentation", "high", "add", "There is no LICENSE file and no license field.")
 _meta("L17", "manifest", "medium", "edit", "The listing icon is missing, unreadable, not square or not where "
       "expected.", automatic="conditional", also=[Basis(SRC_VALIDATE), Basis(SRC_VERIFIED_ISSUE, conflicts=True)],
@@ -78,7 +92,9 @@ _meta("L19", "manifest", "medium", "edit", "displayName or author.name holds inv
 _meta("L20", "manifest", "high", "edit", "A component key is misspelled or sits inside experimental.")
 _meta("L21", "manifest", "high", "edit", "A component path climbs out, is absolute or does not start with ./.",
       also=[Basis(SRC_MANIFEST)],
-      notes="An https:// bundle in mcpServers is allowed here, as the reference allows it; B06 reports the bundle.")
+      notes="An https:// bundle in mcpServers is allowed here, as the reference allows it; B06 reports the bundle. "
+            "Command map sources, experimental themes and monitors paths and their top-level forms are read too; for "
+            "themes and monitors the source is the reference, not the checklist.")
 _meta("L22", "manifest", "high", "edit", "description, version or author is not set.")
 _meta("L23", "manifest", "medium", "edit", "A listing link is not https.",
       notes="The reference asks for https in four fields; homepage is SubmitReady's addition. The warning is our "
@@ -118,23 +134,24 @@ _meta("B02", "mcp", "low", "replace", "The plugin has an MCP server that runs on
       also=[Basis(SRC_CHECKLIST, conflicts=True)], conflicts=REFUSED_NOT_HELD, publisher="not_verified",
       verified_effect="a note", notes="Awaits Byterive's own Validate run.")
 _meta("B03", "hooks", "medium", "edit", "A hook or server command uses another variable, a substitution, a wildcard "
-      "or an inline program.", notes="Wildcards are found by pattern, so an argument holding ? or * can be flagged.")
-_meta("B04", "hooks", "high", "edit", "A command or script climbs above ${CLAUDE_PLUGIN_ROOT}.")
+      "or an inline program.", notes="headersHelper and monitor commands are read too; the checklist does not name them, so those findings are marked inferred. They are held, not blocked. Wildcards are found by pattern, so an argument holding ? or * can be flagged.")
+_meta("B04", "hooks", "high", "edit", "A command or script climbs above ${CLAUDE_PLUGIN_ROOT}.",
+      notes="headersHelper and monitor commands are read too; the checklist does not name them, so those findings are marked inferred.")
 _meta("B05", "mcp", "high", "edit", "An MCP server entry is invalid or its remote address is not https.",
       also=[Basis(SRC_MCP)],
       notes="The checklist lists the types http, sse and ws. Claude Code also loads streamable-http, which is still "
-            "reported, rated medium. Entries of type sdk, which Claude Code skips, are not treated specially.")
+            "reported, rated medium. An sdk server is blocked because only an SDK host can register one.")
 _meta("B06", "mcp", "high", "replace", "An MCP server is declared as a .mcpb or .dxt bundle.")
 _meta("B07", "mcp", "high", "edit", "An MCP server starts through a shell or a package script.")
 _meta("B08", "hooks", "medium", "edit", "A hook or server runs something the validator may not follow.",
-      notes="An approximation: variables and substitutions inside scripts are not checked.")
+      notes="headersHelper and monitor commands are read too; the checklist does not name them, so those findings are marked inferred. An approximation: variables and substitutions inside scripts are not checked.")
 
 # ---- packages
 _meta("B09", "packages", "medium", "edit", "A launcher runs a package that is unpinned, or pinned without Verified "
       "status.", verified_effect="a pinned package is held instead of blocked",
-      notes="That a pinned package blocks without Verified status is inferred. Launchers are found by pattern.")
+      notes="headersHelper and monitor commands are read too; the checklist does not name them, so those findings are marked inferred. That a pinned package blocks without Verified status is inferred. Launchers are found by pattern.")
 _meta("B10", "packages", "medium", "remove", "Something the plugin runs installs packages or fetches code.",
-      notes="The checklist states the refusal for Verified organizations. Without Verified status the same result is "
+      notes="headersHelper and monitor commands are read too; the checklist does not name them, so those findings are marked inferred. The checklist states the refusal for Verified organizations. Without Verified status the same result is "
             "marked inferred: only Verified organizations may run packages at all.")
 _meta("B11", "packages", "medium", "review", "A root lockfile makes Claude Code install packages.",
       also=[Basis(SRC_VERIFIED_ISSUE, conflicts=True)], conflicts=REFUSED_NOT_HELD)
@@ -177,3 +194,14 @@ _meta("L33", "hooks", "low", "review", "The plugin ships a mod.",
       conflicts="The checklist accepts a modules array in hooks.json; publishers report mods refused without Verified "
                 "status.", notes="Provisional.")
 _meta("L34", "layout", "low", "review", "The plugin has workflows.", publisher="not_verified", verified_effect="the rule is not run", notes="One publisher report. Provisional.")
+
+# ---- what Claude Code itself does not load or run
+_meta("L35", "manifest", "high", "edit", "plugin.json names a component path that is not in the plugin.", notes="Only paths plugin.json names are looked for; an absent default folder is fine. A missing "
+      "hooks, MCP or LSP file is also held by L32. Paths behind a link or submodule are left to L09.")
+_meta("L36", "manifest", "high", "edit", "A component path holds a backslash.",
+      notes="Documented for Claude Code on macOS and Linux. What the directory does is not documented.")
+_meta("B26", "mcp", "low", "rename", "An MCP server has a name Claude Code keeps for a built-in server.", notes="The page says the reserved names include these five, so the list may be incomplete. It "
+      "does not say whether a plugin's server is skipped too.")
+_meta("B27", "configuration", "high", "edit", "A headersHelper or monitor command uses a ${user_config.*} value.",
+      also=[Basis(SRC_MCP)],
+      notes="Shell-form hook commands reject these values too; no rule reports that yet.")
diff --git a/submitready/rules/manifest.py b/submitready/rules/manifest.py
index 4506479..2172210 100644
--- a/submitready/rules/manifest.py
+++ b/submitready/rules/manifest.py
@@ -7,6 +7,7 @@ from ..core import images
 from ..core.configs import BUNDLES
 from ..core.engine import SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VALIDATE, found, rule, strip_blocks
 from ..core.evidence import Basis
+from .readers import declared_paths
 from .common import (COMPONENT_KEYS, KNOWN_KEYS, LICENSE_NAMES, LISTING_URLS, README_NAMES, _ext, _norm_key, _paths,
                      _top_name)
 
@@ -36,6 +37,40 @@ HIDDEN = re.compile(r"<!--.*?-->|<[^>\n]*>|(?<=\])\([^)\n]*\)|https?://\S+", re.
 UNSPACED = re.compile("[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]")
 
 
+LIST_ITEM = re.compile(r"^( *)([-+*]|\d{1,9}[.)])( +|$)")
+RULE_LINE = re.compile(r"^ {0,3}(#{1,6}( |$)|([-*_])( *\3){2,} *$|=+ *$)")  # a heading or a thematic break
+
+
+def without_indented_code(md):
+    """Markdown without its indented code blocks: four columns past the text it sits in, and not inside a
+    paragraph. The paragraphs and items of a list are indented too, and stay."""
+    kept, lists, paragraph = [], [], False  # lists: the content column of each open list item
+    for line in md.split("\n"):
+        wide = line.expandtabs(4)
+        if not wide.strip():
+            kept.append(line)
+            paragraph = False
+            continue
+        indent = len(wide) - len(wide.lstrip(" "))
+        item = LIST_ITEM.match(wide)
+        if not paragraph or item:
+            while lists and indent < lists[-1]:
+                lists.pop()
+        base = lists[-1] if lists else 0
+        if not paragraph and indent >= base + 4:
+            continue  # code
+        kept.append(line)
+        if RULE_LINE.match(wide[base:] if indent >= base else wide):
+            paragraph = False
+        elif item and indent < base + 4:
+            gap = len(item.group(3))
+            lists.append(len(item.group(1)) + len(item.group(2)) + (gap if 1 <= gap <= 4 else 1))
+            paragraph = bool(wide[item.end():].strip())
+        else:
+            paragraph = True
+    return "\n".join(kept)
+
+
 def _count(text):
     return len(re.findall(r"[^\W_][\w'\-]*", text))
 
@@ -50,7 +85,8 @@ def readme(ctx):
     if ctx.data(name) is None and ctx.state(name) == "unreadable":
         return
     text = ctx.text(name) or ""
-    prose = strip_blocks(text)
+    fenced = strip_blocks(text)
+    prose = without_indented_code(fenced)
     words = _count(prose)
     if words >= MIN_README_WORDS:
         visible = _count(HIDDEN.sub(" ", prose))
@@ -66,6 +102,11 @@ def readme(ctx):
                     "not say how these are counted" % (words, unspaced), name, severity="hold",
                     basis=Basis(SRC_CHECKLIST, "inferred", "low"))
         return
+    if _count(fenced) >= MIN_README_WORDS:
+        yield found("too-short-without-indented", "README has %d words outside code blocks and needs %d; the rest are "
+                    "in indented code blocks. How the directory counts those is not documented" % (words,
+                    MIN_README_WORDS), name, basis=Basis(SRC_CHECKLIST, "inferred", "medium"))
+        return
     yield found("too-short", "README has %d words outside code blocks; it needs %d" % (words, MIN_README_WORDS), name)
 
 
@@ -262,17 +303,19 @@ def component_paths(ctx):
     if m is None:
         return
     where = ".claude-plugin/plugin.json"
-    for key in COMPONENT_KEYS:
-        for p in _paths(m.get(key)):
-            if key == "mcpServers" and p.startswith("https://") and p.lower().endswith(BUNDLES):
-                continue  # the reference lets mcpServers name a bundle by address; B06 reports it
-            if ".." in re.split(r"[\\/]", p):
-                yield found("climbs-out:%s:%s" % (key, p), "%s path %s climbs out of the plugin" % (key, p), where)
-            elif os.path.isabs(p) or re.match(r"^[A-Za-z]:", p):
-                yield found("absolute:%s:%s" % (key, p), "%s path %s is absolute" % (key, p), where)
-            elif not (p.startswith("./") or p == "."):
-                yield found("no-dot-slash:%s:%s" % (key, p), "%s path %s must start with ./" % (key, p), where,
-                            basis=SRC_MANIFEST)
+    for key, p in declared_paths(ctx):
+        if key == "mcpServers" and p.startswith("https://") and p.lower().endswith(BUNDLES):
+            continue  # the reference lets mcpServers name a bundle by address; B06 reports it
+        # The checklist row is about the component keys; for themes and monitors the reference is the source.
+        other = SRC_MANIFEST if key not in COMPONENT_KEYS else None
+        if ".." in re.split(r"[\\/]", p):
+            yield found("climbs-out:%s:%s" % (key, p), "%s path %s climbs out of the plugin" % (key, p), where,
+                        basis=other)
+        elif p.startswith(("/", "\\")) or os.path.isabs(p) or re.match(r"^[A-Za-z]:", p):
+            yield found("absolute:%s:%s" % (key, p), "%s path %s is absolute" % (key, p), where, basis=other)
+        elif not (p.startswith("./") or p == "."):
+            yield found("no-dot-slash:%s:%s" % (key, p), "%s path %s must start with ./" % (key, p), where,
+                        basis=SRC_MANIFEST)
 
 
 @rule("L22", "description, author or version not set", "warning", SRC_CHECKLIST,
diff --git a/submitready/rules/packages.py b/submitready/rules/packages.py
index f38cdc4..0024107 100644
--- a/submitready/rules/packages.py
+++ b/submitready/rules/packages.py
@@ -4,7 +4,7 @@ import shlex
 
 from ..core.engine import SRC_CHECKLIST, SRC_HOUSE, code_parts, found, rule
 from ..core.evidence import Basis
-from .readers import LOCKFILES, _run_text, run_sources
+from .readers import inferred_for, LOCKFILES, _run_text, run_sources
 
 PACKAGE_SOURCE_FILES = (".npmrc", "bunfig.toml", "uv.toml", ".yarnrc", ".yarnrc.yml", "pip.conf",
                         ".pypirc", "pnpm-workspace.yaml")
@@ -92,11 +92,14 @@ def launchers(ctx):
             src = where.split(" (")[0]
             key = "%s:%s:%s:%s" % (problem, tag, launcher, pkg)
             if problem == "unpinned":
-                yield found(key, "%s: %s %s is not pinned to an exact version" % (where, launcher, pkg), src)
+                yield found(key, "%s: %s %s is not pinned to an exact version" % (where, launcher, pkg), src,
+                            basis=inferred_for(tag))
             elif problem == "python-unpinned":
-                yield found(key, "Can't confirm which Python code runs: %s: %s %s" % (where, launcher, pkg), src)
+                yield found(key, "Can't confirm which Python code runs: %s: %s %s" % (where, launcher, pkg), src,
+                            basis=inferred_for(tag))
             elif ctx.options.verified:
-                yield found(key, "Runs a pinned npx or uvx package: %s: %s %s" % (where, launcher, pkg), src, "hold")
+                yield found(key, "Runs a pinned npx or uvx package: %s: %s %s" % (where, launcher, pkg), src, "hold",
+                            basis=inferred_for(tag))
             else:
                 yield found(key, "%s: %s %s is pinned, but the directory lets only Verified organizations run packages "
                             "from npm or PyPI" % (where, launcher, pkg), src, basis=Basis(SRC_CHECKLIST, "inferred"))
@@ -112,6 +115,7 @@ def installs(ctx):
             command = re.sub(r"\s+", " ", m.group(0))
             # The checklist states this refusal for Verified organizations. Without the status it is our reading.
             basis = None if ctx.options.verified else Basis(SRC_CHECKLIST, "inferred", "medium")
+            basis = inferred_for(tag, basis)
             yield found("install:%s:%s" % (tag, command), "%s runs %s" % (where, command), where.split(" (")[0],
                         basis=basis)
     for rel in ctx.files:
diff --git a/submitready/rules/readers.py b/submitready/rules/readers.py
index 07b6745..b979d9f 100644
--- a/submitready/rules/readers.py
+++ b/submitready/rules/readers.py
@@ -3,6 +3,9 @@ import os
 import re
 
 from ..core import configs
+from ..core.evidence import Basis
+from ..core.engine import SRC_CHECKLIST
+from .common import COMPONENT_KEYS, _paths
 
 SCRIPT_EXT = {".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".ps1",
               ".bat", ".cmd", ".php", ".go", ".rs", ".lua"}
@@ -97,6 +100,112 @@ def mcp_servers(ctx):
     return out
 
 
+MONITORS_FILE = "monitors/monitors.json"
+MANIFEST = ".claude-plugin/plugin.json"
+
+
+def declared_paths(ctx):
+    """(field, path) for every component path plugin.json names. Inline configuration and evals are not paths."""
+    m = ctx.manifest or {}
+    for key in COMPONENT_KEYS:
+        raw = m.get(key)
+        if key == "commands" and isinstance(raw, dict):
+            for name, entry in raw.items():
+                if isinstance(entry, dict) and isinstance(entry.get("source"), str):
+                    yield "commands.%s.source" % name, entry["source"]
+            continue
+        for path in _paths(raw):
+            yield key, path
+    experimental = m.get("experimental") if isinstance(m.get("experimental"), dict) else {}
+    for key in ("themes", "monitors"):
+        for field, raw in (("experimental.%s" % key, experimental.get(key)), (key, m.get(key))):
+            for path in _paths(raw):
+                yield field, path
+
+
+def helper_commands(ctx):
+    """(source file, server name, command) for every headersHelper. Read as text, never run."""
+    out = []
+    for src, name, cfg in mcp_servers(ctx):
+        if not isinstance(cfg, dict) or cfg.get("headersHelper") is None:
+            continue
+        value = cfg["headersHelper"]
+        if not isinstance(value, str):
+            ctx.incomplete("%s has a headersHelper that is not text (server %s)" % (src, name))
+        elif value.strip():
+            out.append((src, name, value))
+    return out
+
+
+def _monitor_lists(ctx):
+    """(source file, list of monitor entries). A declared value replaces monitors/monitors.json."""
+    m = ctx.manifest or {}
+    experimental = m.get("experimental") if isinstance(m.get("experimental"), dict) else {}
+    declared = experimental.get("monitors", m.get("monitors"))
+    if isinstance(declared, list) and all(isinstance(e, dict) for e in declared):
+        return [(MANIFEST, declared)]
+    if declared is None:
+        if not ctx.exists(MONITORS_FILE):
+            return []
+        rel = MONITORS_FILE
+    elif isinstance(declared, str):
+        rel = configs.normalize(declared)
+        if rel is None:
+            ctx.incomplete("the monitors file %s is outside the plugin folder" % declared)
+            return []
+        if not ctx.exists(rel):
+            ctx.incomplete("the monitors file %s is not in the plugin folder" % rel)
+            return []
+    else:
+        ctx.incomplete("monitors in plugin.json is neither a path nor a list of monitors")
+        return []
+    value, error = ctx.json_file(rel)
+    if error is not None or not isinstance(value, list) or not all(isinstance(e, dict) for e in value):
+        ctx.incomplete("%s could not be read as a list of monitors" % rel)
+        return []
+    return [(rel, value)]
+
+
+def monitor_commands(ctx):
+    """(source file, monitor name, command) for every monitor. Read as text, never run."""
+    out = []
+    for src, entries in _monitor_lists(ctx):
+        for number, entry in enumerate(entries, 1):
+            command = entry.get("command")
+            if command is None:
+                continue
+            if not isinstance(command, str):
+                ctx.incomplete("%s has a monitor command that is not text" % src)
+            elif command.strip():
+                out.append((src, str(entry.get("name", number)), command))
+    return out
+
+
+# Where a command comes from when the checklist's command rows do not name it.
+EXTRA = ("helper", "monitor")
+
+
+def inferred_for(tag, default=None):
+    """The checklist names hook and server commands; applying its rows to other commands is our reading."""
+    return Basis(SRC_CHECKLIST, "inferred", "low") if tag.split(":")[0] in EXTRA else default
+
+
+def declared_commands(ctx):
+    """(source file, command, origin) for every command the configuration names. origin is "" for hooks and
+    servers, which the checklist names, and helper or monitor for the others."""
+    out = []
+    for src, event, h in hook_entries(ctx):
+        if hook_type(h) == "command" and h.get("command"):
+            out.append((src, str(h["command"]), ""))
+    for src, name, cfg in mcp_servers(ctx):
+        command = server_command(cfg)
+        if command:
+            out.append((src, command, ""))
+    out += [(src, command, "helper") for src, _, command in helper_commands(ctx)]
+    out += [(src, command, "monitor") for src, _, command in monitor_commands(ctx)]
+    return out
+
+
 def server_args(cfg):
     """The args list, or [] if it is something else. configs reports a wrong type."""
     args = cfg.get("args")
@@ -129,6 +238,10 @@ def run_sources(ctx):
         cmd = server_command(cfg)
         if cmd:
             out.append(("%s (server %s)" % (src, name), cmd, "server:%s:%s" % (src, name)))
+    for src, name, cmd in helper_commands(ctx):
+        out.append(("%s (headersHelper of server %s)" % (src, name), cmd, "helper:%s:%s" % (src, name)))
+    for src, name, cmd in monitor_commands(ctx):
+        out.append(("%s (monitor %s)" % (src, name), cmd, "monitor:%s:%s" % (src, name)))
     for rel in script_files(ctx):
         text = ctx.text(rel)
         if text is not None:
diff --git a/submitready/rules/runtime.py b/submitready/rules/runtime.py
new file mode 100644
index 0000000..86f79fe
--- /dev/null
+++ b/submitready/rules/runtime.py
@@ -0,0 +1,75 @@
+"""What Claude Code itself will not load or run (L35, L36, B26, B27).
+
+These are runtime failures read from the Claude Code documentation, not restrictions of the plugin
+directory: the checklist says nothing about them.
+"""
+from ..core import configs, layout
+from ..core.engine import SRC_LOADING, SRC_MANIFEST, SRC_MCP, found, rule
+from ..core.evidence import Basis
+from ..core.redact import redact
+from .readers import declared_paths, has_servers, helper_commands, mcp_servers, monitor_commands
+
+MANIFEST = ".claude-plugin/plugin.json"
+# The names the MCP page gives. It says "including", so there may be others.
+RESERVED_SERVER_NAMES = ("workspace", "claude-in-chrome", "computer-use", "Claude Preview", "Claude Browser")
+OPTION = "${" + "user_config."
+
+
+def _present(ctx, rel):
+    """Is there a file or folder at rel, or something that keeps it from being looked at?"""
+    if rel == "." or ctx.exists(rel) or any(f.startswith(rel + "/") for f in ctx.files):
+        return True
+    # Behind a link or a submodule: L09 reports those, and what is behind them was not read.
+    held = set(ctx.layout.links) | set(ctx.layout.submodules)
+    if any(h.startswith(rel + "/") for h in held):
+        return True
+    parts = rel.split("/")
+    return any("/".join(parts[:i]) in held for i in range(1, len(parts) + 1))
+
+
+@rule("L35", "Component path not found", "block", SRC_MANIFEST,
+      "Add the file or folder, or take the path out of plugin.json. A default folder you have not named need not exist.")
+def missing_paths(ctx):
+    for field, path in declared_paths(ctx):
+        # A path that climbs out or is absolute is L21's; a web address is not a file.
+        if "://" in path or ".." in path.replace("\\", "/").split("/"):
+            continue
+        rel = configs.normalize(path)
+        if rel is None or layout.env_kind(rel) or _present(ctx, rel):
+            continue
+        yield found("missing:%s:%s" % (field, path), "%s names %s, which is not in the plugin folder, or git ignores "
+                    "it; Claude Code does not load it" % (field, path), MANIFEST)
+
+
+@rule("L36", "Backslash in a component path", "warning", SRC_LOADING,
+      "Write component paths with forward slashes, such as ./commands/deploy.md.")
+def backslashes(ctx):
+    for field, path in declared_paths(ctx):
+        if "\\" in path and "://" not in path:
+            yield found("backslash:%s:%s" % (field, path), "%s path %s holds a backslash: Claude Code rejects it on "
+                        "macOS and Linux, so the component loads on Windows only; what the directory does with it is "
+                        "not documented" % (field, path), MANIFEST)
+
+
+@rule("B26", "Reserved MCP server name", "warning", SRC_MCP, "Give the server another name.", applies=has_servers)
+def reserved_names(ctx):
+    for src, name, cfg in mcp_servers(ctx):
+        if name in RESERVED_SERVER_NAMES:
+            yield found("name:%s" % name, "server %s has a name Claude Code keeps for a built-in server; it skips a "
+                        "configured server with such a name, and the page does not say whether a plugin's server is "
+                        "treated the same" % name, src, basis=Basis(SRC_MCP, "inferred", "low"))
+
+
+@rule("B27", "Option value in a command Claude Code will not fill in", "block", SRC_MANIFEST,
+      "Keep ${user_config.*} out of headersHelper and monitor commands. For a server, put it in headers or have the "
+      "helper script read a config file. A monitor script has to get the value on its own.")
+def options_in_commands(ctx):
+    for src, name, command in helper_commands(ctx):
+        if OPTION in command:
+            yield found("helper:%s" % redact(name), "headersHelper of server %s uses an option value, which is never "
+                        "filled in there: Claude Code refuses the server, or hands the text to the shell as it is"
+                        % redact(name), src, basis=Basis(SRC_MCP, None, "high"))
+    for src, name, command in monitor_commands(ctx):
+        if OPTION in command:
+            yield found("monitor:%s" % redact(name), "monitor %s uses an option value in its command; Claude Code "
+                        "fails the monitor instead of running it" % redact(name), src)
diff --git a/tests/test_contract.py b/tests/test_contract.py
index d44f1b1..ec965eb 100644
--- a/tests/test_contract.py
+++ b/tests/test_contract.py
@@ -242,7 +242,7 @@ class AutomaticFixTest(helpers.PluginTest):
 
 
 PINNED = ["L04-9290bd744309", "L16-4864da0740da", "L28-eee50ad5e97c", "L30-979f65a569b9", "L17-926b738fd6ee"]
-PINNED_RULES = ("2027.01.02.1", "64882a5e964dadda")
+PINNED_RULES = ("2027.01.02.3", "cd2c8eecf0cc9b9c")
 
 if __name__ == "__main__":
     unittest.main()
diff --git a/tests/test_phase4b1.py b/tests/test_phase4b1.py
new file mode 100644
index 0000000..f47aede
--- /dev/null
+++ b/tests/test_phase4b1.py
@@ -0,0 +1,311 @@
+"""Phase 4B.1: component paths, headersHelper and monitor commands, server names and types, indented code."""
+import json
+import os
+import types
+import unittest
+
+from submitready import api
+from submitready.core import engine
+from submitready.rules import catalogue, load, manifest as manifest_rules, runtime
+from tests import helpers
+
+ROOT = helpers.PLUGIN_ROOT
+OPTION = "${" + "user_config.token}"
+PIPE = "| " + "sh"  # split so that this file does not read as a piped download
+CURL = "cu" + "rl -s https://example.org/x.sh "
+URL = "https://example.com/mcp"
+REMOTE = {"type": "http", "url": URL}
+NODE_HELPER = "node " + ROOT + "/helper.js"
+SKILL = "---\ndescription: Say hi.\n---\n\nSay hi.\n"
+WORDS = " ".join(["word"] * 45)
+
+
+def servers(**found):
+    return json.dumps({"mcpServers": found})
+
+
+def helper(command):
+    return {".mcp.json": servers(api=dict(REMOTE, headersHelper=command))}
+
+
+def monitors(command, **extra):
+    return json.dumps([dict({"name": "watch", "description": "Watch.", "command": command}, **extra)])
+
+
+class Case(helpers.PluginTest):
+    def build(self, files=None, **kwargs):
+        self.count = getattr(self, "count", 0) + 1
+        return helpers.write_plugin(os.path.join(self.tmp, str(self.count)), files=files or {}, **kwargs)
+
+    def result(self, rule_id, files=None, verified=False, **kwargs):
+        return engine.run(self.build(files, **kwargs), engine.Options(verified), [load()[rule_id]])
+
+    def got(self, rule_id, files=None, **kwargs):
+        """(result word, key) of each finding."""
+        return [(f.severity, f.key) for f in self.result(rule_id, files, **kwargs).findings]
+
+    def keys(self, rule_id, **fields):
+        return [k for _, k in self.got(rule_id, manifest=helpers.good_manifest(**fields))]
+
+    def status(self, rule_id, files=None, **kwargs):
+        return self.result(rule_id, files, **kwargs).checks[0]["status"]
+
+
+class PathFormTest(Case):
+    def test_themes_monitors_and_command_sources_are_read(self):
+        for fields, expected in (
+                ({"experimental": {"themes": "../shared"}}, "climbs-out:experimental.themes:../shared"),
+                ({"experimental": {"themes": ["themes"]}}, "no-dot-slash:experimental.themes:themes"),
+                ({"experimental": {"monitors": "/etc/m.json"}}, "absolute:experimental.monitors:/etc/m.json"),
+                ({"themes": "../t"}, "climbs-out:themes:../t"),
+                ({"monitors": "m.json"}, "no-dot-slash:monitors:m.json"),
+                ({"commands": {"about": {"source": "../a.md"}}}, "climbs-out:commands.about.source:../a.md")):
+            self.assertEqual(self.keys("L21", **fields), [expected], fields)
+
+    def test_inline_values_and_evals_are_not_paths(self):
+        fields = {"experimental": {"monitors": [{"name": "m", "command": "x", "description": "d"}], "evals": "evals"},
+                  "commands": {"about": {"content": "Explain."}}, "hooks": {"hooks": {}}, "mcpServers": {},
+                  "lspServers": {}}
+        for rule_id in ("L21", "L35", "L36"):
+            self.assertEqual(self.keys(rule_id, **fields), [], rule_id)
+
+
+class MissingPathTest(Case):
+    def test_every_kind_of_component_path(self):
+        cases = [("skills", "./no/"), ("commands", "./no.md"), ("commands", ["./no/"]), ("agents", "./no.md"),
+                 ("hooks", "./no.json"), ("mcpServers", "./no.json"), ("lspServers", "./no.json"),
+                 ("outputStyles", "./no/"), ("workflows", "./no.js")]
+        for key, value in cases:
+            path = value[0] if isinstance(value, list) else value
+            self.assertEqual(self.got("L35", manifest=helpers.good_manifest(**{key: value})),
+                             [("block", "missing:%s:%s" % (key, path))], key)
+        for field in ("themes", "monitors"):
+            self.assertEqual(self.keys("L35", experimental={field: "./no.json"}),
+                             ["missing:experimental.%s:./no.json" % field])
+            self.assertEqual(self.keys("L35", **{field: "./no.json"}), ["missing:%s:./no.json" % field])
+        self.assertEqual(self.keys("L35", commands={"about": {"source": "./no.md"}}),
+                         ["missing:commands.about.source:./no.md"])
+
+    def test_absent_default_folders_that_nobody_named_are_fine(self):
+        self.assertEqual(self.got("L35", skill=False), [])
+        self.assertEqual(self.status("L35", skill=False), "passed")
+
+    def test_a_default_folder_that_is_named_and_absent_blocks(self):
+        self.assertEqual(self.got("L35", skill=False, manifest=helpers.good_manifest(skills="./skills/")),
+                         [("block", "missing:skills:./skills/")])
+
+    def test_paths_that_are_there(self):
+        files = {"commands/hi.md": SKILL, "themes/a.json": "{}"}
+        for value in (".", "./", "./skills", "./skills/", "./skills/release-notes"):
+            self.assertEqual(self.keys("L35", skills=value), [], value)
+        self.assertEqual(self.got("L35", files, manifest=helpers.good_manifest(
+            commands="./commands/hi.md", experimental={"themes": "./themes/"})), [])
+
+    def test_bundle_addresses_environment_files_and_climbing_paths_are_left_to_other_rules(self):
+        for fields in ({"mcpServers": "https://example.com/s.mcpb"}, {"hooks": "./.env"}, {"skills": "../no"},
+                       {"skills": "./a/../no"}):
+            self.assertEqual(self.keys("L35", **fields), [], fields)
+
+    def test_a_missing_hook_file_is_also_still_held(self):
+        manifest = helpers.good_manifest(hooks="./no.json")
+        self.assertEqual([s for s, _ in self.got("L32", manifest=manifest)], ["hold"])
+        self.assertEqual([s for s, _ in self.got("L35", manifest=manifest)], ["block"])
+
+    def test_a_case_that_differs_is_missing(self):
+        self.assertEqual(self.keys("L35", skills="./Skills/"), ["missing:skills:./Skills/"])
+
+    @unittest.skipUnless(helpers.has_git(), "needs git")
+    def test_a_file_git_ignores_is_missing(self):
+        root = self.build({"commands/hi.md": SKILL, ".gitignore": "commands/\n"},
+                          manifest=helpers.good_manifest(commands="./commands/"))
+        helpers.git_init(root)
+        found = engine.run(root, rules=[load()["L35"]]).findings
+        self.assertEqual(len(found), 1)
+        self.assertIn("git ignores it", found[0].detail)
+
+    def test_behind_a_link_is_not_called_missing(self):
+        root = self.build()
+        try:
+            os.symlink(os.path.join(root, "skills"), os.path.join(root, "linked"), target_is_directory=True)
+        except (OSError, NotImplementedError):
+            self.skipTest("this system can't make links")
+        helpers.put(root, ".claude-plugin/plugin.json",
+                    json.dumps(helpers.good_manifest(skills="./linked/release-notes")))
+        self.assertEqual(engine.run(root, rules=[load()["L35"]]).findings, [])
+
+
+class HeldPathTest(unittest.TestCase):
+    def test_a_folder_holding_only_a_submodule_or_link_is_not_called_missing(self):
+        for links, submodules in (([], ["ext/lib"]), (["ext/lib"], [])):
+            ctx = types.SimpleNamespace(files=[], exists=lambda rel: False,
+                                        layout=types.SimpleNamespace(links=links, submodules=submodules))
+            for rel in ("ext", "ext/lib", "ext/lib/skill"):
+                self.assertTrue(runtime._present(ctx, rel), rel)
+            self.assertFalse(runtime._present(ctx, "other"))
+
+
+class BackslashTest(Case):
+    FILES = {"extra/hi.md": SKILL}
+
+    def test_a_backslash_warns_and_the_file_is_not_called_missing(self):
+        manifest = helpers.good_manifest(commands="./extra\\hi.md")
+        self.assertEqual(self.got("L36", self.FILES, manifest=manifest),
+                         [("warning", "backslash:commands:./extra\\hi.md")])
+        self.assertEqual(self.got("L35", self.FILES, manifest=manifest), [])
+        self.assertEqual(self.got("L21", self.FILES, manifest=manifest), [])
+
+    def test_forward_slashes_do_not(self):
+        self.assertEqual(self.got("L36", self.FILES, manifest=helpers.good_manifest(commands=["./extra/hi.md"])), [])
+
+    def test_a_windows_style_start_also_fails_the_form_check(self):
+        self.assertEqual(self.keys("L21", commands=".\\extra"), ["no-dot-slash:commands:.\\extra"])
+        self.assertEqual(self.keys("L36", commands=".\\extra"), ["backslash:commands:.\\extra"])
+
+
+class ServerNameAndTypeTest(Case):
+    def test_each_reserved_name_warns_wherever_it_is_declared(self):
+        for name in runtime.RESERVED_SERVER_NAMES:
+            self.assertEqual(self.got("B26", {".mcp.json": servers(**{name: REMOTE})}),
+                             [("warning", "name:%s" % name)])
+        self.assertEqual(len(self.got("B26", manifest=helpers.good_manifest(mcpServers={"workspace": REMOTE}))), 1)
+
+    def test_near_misses_do_not(self):
+        for name in ("Workspace", "workspace2", "claude_preview", "anthropic-skills", "notes"):
+            self.assertEqual(self.got("B26", {".mcp.json": servers(**{name: REMOTE})}), [], name)
+
+    def test_an_sdk_server_says_why_it_is_blocked(self):
+        for cfg in ({"type": "sdk", "name": "host"}, {"type": "sdk", "url": URL},
+                    {"type": "sdk", "command": "host"}):
+            found = self.result("B05", {".mcp.json": servers(host=cfg)}).findings
+            self.assertEqual([(f.severity, f.key) for f in found], [("block", "sdk:host")], cfg)
+            self.assertIn("only an SDK host application", found[0].detail)
+
+    def test_other_servers_are_checked_as_before(self):
+        self.assertEqual(self.got("B05", {".mcp.json": servers(a={"type": "http"})}),
+                         [("block", "no-command-or-url:a")])
+        self.assertEqual(self.got("B05", {".mcp.json": servers(a=REMOTE, b={"command": "x"})}), [])
+
+
+class HeadersHelperTest(Case):
+    def test_an_option_value_blocks(self):
+        self.assertEqual(self.got("B27", helper("echo " + OPTION)), [("block", "helper:api")])
+        self.assertEqual(self.got("B03", helper("echo " + OPTION)), [])
+
+    def test_an_ordinary_node_helper(self):
+        files = dict(helper(NODE_HELPER), **{"helper.js": "console.log('{}')\n"})
+        for rule_id in ("B01", "B02", "B03", "B04", "B07", "B09", "B10", "B27"):
+            self.assertEqual(self.got(rule_id, files), [], rule_id)
+        held = self.result("B08", files).findings
+        self.assertEqual([(f.severity, f.key) for f in held], [("hold", "helper:not-shell:helper.js")])
+        self.assertEqual(held[0].as_dict()["confidence"], "low")
+
+    def test_a_plain_shell_helper_is_followed(self):
+        files = dict(helper(ROOT + "/helper.sh"), **{"helper.sh": "#!/bin/sh\necho '{}'\n"})
+        for rule_id in ("B03", "B08", "B27"):
+            self.assertEqual(self.got(rule_id, files), [], rule_id)
+
+    def test_the_command_rules_read_it(self):
+        launcher = helpers.NPX + " some-helper"
+        for rule_id, command, severity in (("B03", "echo $(get-token)", "hold"), ("B04", ROOT + "/../x.sh", "block"),
+                                           ("B09", launcher, "block"), ("B10", helpers.PIP_INSTALL + " x", "refused"),
+                                           ("B24", CURL + PIPE, "warning")):
+            found = self.result(rule_id, helper(command)).findings
+            self.assertEqual([f.severity for f in found], [severity], rule_id)
+            if rule_id != "B24":
+                self.assertEqual(found[0].as_dict()["confidence"], "low", rule_id)
+
+    def test_a_helper_that_is_not_text_leaves_the_checks_incomplete(self):
+        for rule_id in ("B03", "B08", "B27", "B10"):
+            self.assertEqual(self.status(rule_id, helper(["x"])), "not_checked", rule_id)
+        for rule_id, expected in (("B02", "passed"), ("B07", "passed")):
+            self.assertEqual(self.status(rule_id, helper(["x"])), expected, rule_id)
+
+
+class MonitorTest(Case):
+    def declared(self, command):
+        """The same monitor in each place Claude Code reads one from."""
+        entry = json.loads(monitors(command))
+        yield {"monitors/monitors.json": monitors(command)}, helpers.good_manifest()
+        yield {"config/m.json": monitors(command)}, helpers.good_manifest(
+            experimental={"monitors": "./config/m.json"})
+        yield {}, helpers.good_manifest(experimental={"monitors": entry})
+        yield {}, helpers.good_manifest(monitors=entry)
+
+    def test_every_place_is_read(self):
+        for files, manifest in self.declared("echo " + OPTION):
+            self.assertEqual(self.got("B27", files, manifest=manifest), [("block", "monitor:watch")], manifest)
+        for files, manifest in self.declared(helpers.PIP_INSTALL + " x"):
+            self.assertEqual([s for s, _ in self.got("B10", files, manifest=manifest)], ["refused"], manifest)
+
+    def test_a_declared_value_replaces_the_default_file(self):
+        files = {"monitors/monitors.json": monitors("echo " + OPTION), "config/m.json": monitors("echo ok")}
+        manifest = helpers.good_manifest(experimental={"monitors": "./config/m.json"})
+        self.assertEqual(self.got("B27", files, manifest=manifest), [])
+
+    def test_a_monitor_command_with_a_variable_is_held_not_blocked(self):
+        self.assertEqual([s for s, _ in self.got("B03", {"monitors/monitors.json": monitors("tail $LOG")})], ["hold"])
+
+    def test_what_cannot_be_read_is_never_a_pass(self):
+        bad = ({"monitors/monitors.json": "{ not json"}, {"monitors/monitors.json": "{}"},
+               {"monitors/monitors.json": monitors(7)}, {"monitors/monitors.json": "[1]"})
+        for files in bad:
+            for rule_id in ("B03", "B27"):
+                self.assertEqual(self.status(rule_id, files), "not_checked", files)
+        for manifest in (helpers.good_manifest(experimental={"monitors": "./no.json"}),
+                         helpers.good_manifest(experimental={"monitors": 7})):
+            self.assertEqual(self.status("B27", manifest=manifest), "not_checked")
+        self.assertEqual(engine.run(self.build(bad[0])).exit_code(), 4)
+
+
+class NeverRunTest(Case):
+    def test_commands_are_read_and_not_run(self):
+        marker = os.path.join(self.tmp, "ran").replace("\\", "/")
+        command = 'echo x > "%s"' % marker
+        files = helper(command)
+        files["monitors/monitors.json"] = monitors(command)
+        files["hooks/hooks.json"] = json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command",
+                                                                              "command": command}]}]}})
+        engine.run(self.build(files))
+        self.assertFalse(os.path.exists(marker))
+
+
+class HookAndServerCommandsUnchangedTest(Case):
+    def test_they_still_block_with_the_same_keys(self):
+        files = {".mcp.json": servers(a={"command": "run", "args": ["$HOME"]})}
+        self.assertEqual(self.got("B03", files), [("block", "variable:$HOME:run $HOME")])
+
+
+class IndentedCodeTest(Case):
+    def visible(self, text):
+        return manifest_rules._count(manifest_rules.without_indented_code(text))
+
+    def test_code_is_not_counted(self):
+        for text in ("    %s\n", "Text\n\n    %s\n", "# Title\n    %s\n", "Text\n\n\t%s\n",
+                     "- Item\n\n      %s\n", "- Item\n\nAfter the list.\n\n    %s\n", "Text\n---\n    %s\n",
+                     "Text\n\n    first\n\n    %s\n"):
+            self.assertLess(self.visible(text % WORDS), 45, repr(text))
+
+    def test_prose_that_is_merely_indented_is_counted(self):
+        for text in ("Text\n    %s\n", "- Item\n\n    %s\n", "- Item\n    %s\n", "1. Item\n\n   %s\n",
+                     "- a\n    - b\n\n      %s\n", "- Item\n\n  Second.\n\n    %s\n", "- Item\nlazy line\n\n  %s\n",
+                     "   %s\n"):
+            self.assertGreaterEqual(self.visible(text % WORDS), 45, repr(text))
+
+    def test_the_finding_says_why(self):
+        self.assertEqual(self.got("L15", readme="# T\n\n    %s\n" % WORDS), [("block", "too-short-without-indented")])
+        self.assertEqual(self.got("L15", readme="# T\n\n```\n%s\n```\n" % WORDS), [("block", "too-short")])
+        self.assertEqual(self.got("L15", readme="# T\n\n- Item\n\n    %s\n" % WORDS), [])
+
+
+class EffectTest(unittest.TestCase):
+    def test_every_rule_is_named_and_none_falls_back_to_a_default(self):
+        effects = {r["id"]: r["effect"] for r in api.list_rules()}
+        self.assertEqual(set(effects), set(catalogue.EFFECT_OF))
+        self.assertEqual({k for k, v in effects.items() if v == "runtime"}, {"B26", "B27", "L35", "L36"})
+        self.assertEqual({k for k, v in effects.items() if v == "both"},
+                         {"B04", "B05", "B18", "L03", "L21", "L25", "L26"})
+        self.assertEqual({k for k, v in effects.items() if v == "house"}, {"L17", "L31", "L32"})
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_rule_examples.py b/tests/test_rule_examples.py
index af8ad53..c8afecb 100644
--- a/tests/test_rule_examples.py
+++ b/tests/test_rule_examples.py
@@ -40,6 +40,11 @@ def skill(front):
     return "---\n%s\n---\n\nWrite them.\n" % front
 
 
+RESERVED = servers(workspace={"type": "http", "url": "https://example.com/mcp"})
+OPTION_HELPER = servers(notes={"type": "http", "url": "https://example.com/mcp",
+                              "headersHelper": "echo ${" + "user_config.key}"})
+
+
 # rule id: (what a passing plugin adds, what a failing one adds). Each is write_plugin's arguments.
 EXAMPLES = {
     "L01": ({}, {"manifest": None}),
@@ -67,6 +72,11 @@ EXAMPLES = {
     "L25": ({}, {"files": {"skills/release-notes/SKILL.md": skill("description: [a, b]")}}),
     "L26": ({}, {"files": {"skill/other/SKILL.md": helpers.GOOD_SKILL}}),
     "L27": ({}, {"manifest": MANIFEST(hooks="./hooks/hooks.json"), "files": {"hooks/hooks.json": '{"hooks": {}}'}}),
+    "L35": ({"manifest": MANIFEST(skills="./skills/")}, {"manifest": MANIFEST(commands="./nothing/")}),
+    "L36": ({"manifest": MANIFEST(skills="./skills/")},
+            {"manifest": MANIFEST(commands="./extra\\hi.md"), "files": {"extra/hi.md": skill("description: Hi.")}}),
+    "B26": ({"files": {".mcp.json": REMOTE}}, {"files": {".mcp.json": RESERVED}}),
+    "B27": ({"files": {".mcp.json": REMOTE}}, {"files": {".mcp.json": OPTION_HELPER}}),
     "L28": ({}, {"files": {"scripts/run.py": "print(1)\n"}}),
     "L29": ({"manifest": {k: v for k, v in MANIFEST().items() if k != "icon"}}, {"manifest": MANIFEST(extra=1)}),
     "L30": ({"manifest": {k: v for k, v in MANIFEST().items() if k != "icon"}}, {}),
~~~~
