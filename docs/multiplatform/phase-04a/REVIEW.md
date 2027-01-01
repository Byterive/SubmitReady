---
title: Phase 4A review file
summary: Consolidated reports and code diff for independent review.
keywords: [phase 4a, tests, review]
status: final
updated: 2027-01-02
---

# Phase 4A review file

Everything needed to review Phase 4A without repository access. Branch feature/multi-platform-validation, code at 1ea5d29, CI passed. Nothing was merged, published or submitted, and B01 and B02 report what they did before.

The code diff at the end starts after the pure module split (6781cdf), which moved code without changing behaviour.

## Phase 4A implementation report

Rule set 2027.01.02.1, schema 1.1 (unchanged). 59 rules (was 53). B01 and B02 report exactly what they did before.

### Commits

| Commit | What |
| - | - |
| 6781cdf | Pure split of layout.py and behaviour.py; frozen schema 1.1. All 410 tests passed unchanged, rule-set digest unchanged. |
| c0591de | Rule changes and six provisional advisories. |
| 310d14c | Piped-download advisory reads scripts the way the package rules do (a false positive found on a real plugin). |
| 869f9dc | User documents outside docs/multiplatform, page generator. |
| 07ca173 | Six gaps found in review: L09 fixed copy, absolute links and .gitmodules; L21 limited to bundle addresses; L33 unreadable and named hook files; L19 fullwidth. |

### Judgement calls to check

1. **L09 exits 4 for content it did not see.** A link pointing outside the plugin's own files, a submodule or an LFS pointer that nothing loads is a warning, and the check is marked not_checked. A link with a relative target to a file of the plugin only warns; an absolute target never counts as inside. The fixed copy leaves links and submodules out, so that status is not carried over to it.
2. **"Loaded" is SubmitReady's definition:** component folders and default files, README and licence, paths plugin.json names, and paths read through CLAUDE_PLUGIN_ROOT. A file a running script imports by itself is not followed.
3. **L15 holds, not blocks,** a short README that is long enough once Japanese or Chinese characters are counted (two per word). The directory's method is unknown.
4. **L19 warns** on Latin beside Japanese, Chinese or Korean, where the checklist says one writing system.
5. **B05 still blocks streamable-http.** Claude Code accepts it; the checklist lists only http, sse and ws.
6. **B10 without Verified status** keeps its result, now marked inferred.
7. **L17:** no code path ever added an icon field. What was suspended is the fixed copy repointing an existing one; the fix text no longer says to set it.
8. **L14 unchanged.** No source supports allowing .ico.
9. **L29 listing fields are now notes** (they were warnings), so that following B25's advice does not raise a warning.

### Split

layout.py (L01-L14), manifest.py (L15-L23), components.py (L24-L27), behaviour.py (B01-B08), packages.py (B09-B12), disclosure.py (B13-B17), advisory.py (new), readers.py and common.py (shared). The old names still import from layout and behaviour.

### Requirement trace

| Requirement | Status | Evidence |
| - | - | - |
| B01/B02 unchanged, hook types distinguished | Done | readers.hook_type; HookTypeTest; comparison run shows no B01/B02 difference |
| Mods and workflows advisories | Done | L33, L34 |
| B20 scope, unconfirmed apart | Done | B20, B22; PackageTest |
| L09 | Done, with calls 1 and 2 | LinkTest |
| B19 | Done | test_B19_only_npx_and_uv_run |
| L19 | Done, with call 4 | NamesTest |
| L15 | Done, with call 3 | ReadmeTest |
| L08 | Done | AttributeTest; newer lines are not auto-removed |
| B10 | Done | test_B10_is_inferred_without_verified_status |
| B11, L28 conflicts kept | Done (already so) | ConflictTest |
| L17 | Done, see call 7 | IconFieldTest |
| Privacy, runtime fetch, monitors | Done | B23, B24, B25 |
| L14 | Done: no change | EVIDENCE-REVIEW.md |
| L21 | Done | ManifestPathTest |
| L29 | Done | ManifestPathTest |
| MCP documentation for B05 | Partial | type, url and reserved-name passages read; the long page was searched, not read whole |
| Split | Done | 6781cdf |
| CLI and JSON docs at 1.1, user docs apart | Done | docs/; UserDocumentTest |
| Generation tested without committed copies | Done | scripts/gen_docs.py, tests/test_docs.py; suite passes with docs/multiplatform deleted |
| Tests, coverage, CI | See TEST-RESULTS.md | No test removed. Coverage was not measured with a coverage tool |
| Proposals | Done | DISTRIBUTION-PROPOSAL.md, VALIDATION-PROFILES-PROPOSAL.md |
| Push, no merge or publish, stop | See TEST-RESULTS.md | |

### Rollback

`git revert` of the Phase 4A commits in reverse order returns the rule set to 2027.01.02. Callers who saved ids of new rules lose them.

## Rule changes

| Rule | Change | Exit code can | Basis |
| - | - | - | - |
| L08 | ident, working-tree-encoding stop; eol=crlf warns | rise | inferred from Git docs, low |
| L09 | blocks where loaded, else warns | fall (2 to 0 or 4) | official |
| L15 | inline code counts; hidden-only words warn; unspaced text holds | fall | inferred for the last two |
| L19 | one-language names pass; Latin beside East Asian warns | fall | official rule, inferred warning |
| L21 | an https address ending .mcpb or .dxt in mcpServers allowed | no (B06 blocks it) | official |
| L29 | themes, monitors, listing fields are notes | no | official |
| L17, L30 | wording; conflict recorded; fixed copy leaves the icon field | no | conflicting |
| B05 | own message for streamable-http | no | official, medium |
| B10 | inferred without Verified status | no | |
| B19 | npx and uv run only | no (warning) | official |
| B20 | list items without indent read; bun lockfile inferred | rise (rare) | official |
| B22 new | allowed-tools with no install | no | community |
| B23 new | monitors | no | community |
| B24 new | fetched instructions, piped downloads | no | policy text |
| B25 new | remote server without privacy link | no | policy text |
| L33 new | mods | no | community, conflicts with checklist |
| L34 new | workflows | no | community |

B22, B23, L33 and L34 do not run with --verified.

### Runs that can now exit lower (measured)

220 runs: the Phase 3 rule fixtures and the changed cases, each with and without --verified, plain and with --fix-to.

| Case | Check | --fix-to |
| - | - | - |
| unused relative link to a plugin file | 2 to 0 | 0, as before |
| .gitmodules naming no folder | 2 to 0 | 2 to 0 |
| unused link outside, or absolute | 2 to 4 | 0, as before |
| unused submodule or LFS pointer | 2 to 4 | 2 to 4 |
| README long enough with inline code | 2 to 0 | 2 to 0 |
| README long enough only counting Japanese | 2 to 1 | 2 to 1 |
| one-language name, ordinal sign, Latin beside East Asian | 2 to 0 | 2 to 0 |

### Ids

A finding still reported keeps its id. One changes: L19 Latin beside East Asian now has the key mixed-latin. See docs/migration.md.

## Test results

Command: `python -m unittest discover -s tests -t .`. Before Phase 4A: 410 tests. After: 463. No test was removed. Coverage was not measured with a coverage tool.

| Environment | Result |
| - | - |
| Windows, Python 3.14 | 463 run, no failures, 6 skipped |
| Windows, Python 3.13 | 463 run, no failures, 6 skipped |
| Windows, Python 3.11 | 463 run, no failures, 6 skipped |
| Linux (WSL), Python 3.14 | 463 run, no failures, 4 skipped |
| GitHub Actions, 1ea5d29, Python 3.11 and 3.13 | 463 run, no failures, self-check ready |
| Clean copy with docs/multiplatform deleted | 463 run, no failures, 6 skipped; self-check ready |

CI run: https://github.com/Byterive/SubmitReady/actions/runs/53196935615. One warning: two actions target Node.js 20.

Also run on Windows:

- Self-check with --verified: nothing blocks or holds. Without it the repository is blocked by L28, as before.
- pip and pipx install, upgrade, uninstall and reinstall from built wheels (before the last correction commit; packaging did not change in it).
- JSON output of seven runs validated against the schema with jsonschema.
- The Python and shell integration examples.

### Existing tests whose expectations changed

| Test | Change | Why |
| - | - | - |
| test_L09_link | block to warning | approved L09 change |
| L09 failing example | pointer moved into a skill | it must still block |
| test_server_env_warns and B19 example | server command is npx | approved B19 change |
| listing-field test (L29) | warning to note | judgement call |
| saved reports | L30 and L17 fix wording, one "Disagrees with" line | approved L17 change |
| rule-set pin | 2027.01.02.1 | rules changed |

Saved finding ids and the frozen 1.0 schema are unchanged; a frozen 1.1 schema was added.

### Review before push

A second review found six gaps that the first round of tests missed. Each was confirmed with a fixture, fixed and covered by a test (commit 07ca173):

1. A fixed copy could exit 4 for a link it did not contain.
2. An absolute link into the checkout passed as inside the plugin.
3. A submodule named only in .gitmodules no longer blocked.
4. Any https address in mcpServers escaped L21, including ones B06 does not see.
5. L33 passed over an unreadable hook file and named hook files.
6. A fullwidth look-alike beside kanji only warned.

### Not tested

- The portal: no Validate run.
- macOS, and Linux on 3.11 or 3.13 outside CI.
- pipx on Linux.
- The skill in a live Claude session.

## False positive review

### Fixed

| Rule | Was reported | Now |
| - | - | - |
| L19 | Japanese names in kanji and kana, halfwidth kana, long vowel and repeat marks, ordinal signs | nothing |
| L15 | a README whose words are in inline code | passes |
| L21 | the documented https bundle address | left to B06 |
| B19 | any server setting NODE_ENV and the like | npx and uv run only |
| L09 | an unused link blocked | warns |
| L29 | documented listing, theme and monitor fields warned | notes |
| B24 | (new) a printed install hint in a Python script | fixed before release |

### Comparison with the Phase 3 code (4532cf6)

Same inputs, both states of --verified: 108 fixtures and 26 installed plugin folders from the local Claude cache, read only. The comparison covered rule, result, key and exit code.

- No exit code changed on any installed plugin. That sample holds none of the cases that now exit lower: see RULE-CHANGES.md for those.
- Differences on them: L08 eol=crlf warnings, B22, B25 and L33 advisories, L29 warning to note.
- That run used the current fixtures, where the L09 and B19 failing examples were rewritten. A second run on the Phase 3 fixtures and the changed cases found the lowered exits.

This says nothing about what the portal would do with those plugins.

### Still likely to be wrong

B24 matches wording and misses rephrasing. B25 cannot see a privacy link kept on a website. L19 judges by Unicode character names. L09 may warn about a link that a script does load.

## Evidence review (2027-01-02)

### Pages downloaded and what was taken

Read by searching for the passages used, not whole, except the checklist sections named.

| Page | Used for |
| - | - |
| Pre-submission checklist (unchanged; install, pinning and MCP sections reread) | B05, B10, B19, B20, L09, L15, L19 |
| Manifest reference (unchanged) | L21, L29 |
| MCP documentation | B05, B25 |
| Loading and host-marketplace pages | L09 |
| Components page | B23, L29 |
| Mods reference | L33 |
| Hooks reference | hook type names |
| Software Directory Policy | B24 (2F), B25 (3A) |
| Git attributes | L08 |
| Issue 7024 (unchanged since 2026-12-27) | B22, B23, L33, L34 |

Six sources were added: CL-MCP, CL-MODS, CL-LOADING, CL-COMPONENTS, CL-POLICY, GIT-ATTR.

### Conflicts kept

| Rule | Conflict |
| - | - |
| B01, B02, B11, L24, L28 | as in Phase 3 |
| L17, L30 | listing field in the reference; one publisher reports the field flagged |
| L33 | checklist accepts a modules array; publishers report mods refused |
| B05 | Claude Code accepts streamable-http; checklist lists three types. Noted, not marked as a conflict: the pages answer different questions |

### Not supported

- **L14 and .ico:** the portal text quoted in the issue lists ICO among images in its Verified-only file rule. The checklist still holds .ico. Nothing changed.
- **B20 for uv:** the limit appears only in the npm lockfile section.

No community report was turned into a blocking rule in this phase.

## Remaining issues

### Waiting on you or the portal

- The three probe plugins have not been run through Validate, so B01 and B02 are unchanged. B01 checks command hooks only, while quoted portal text covers every type.
- The portal report expires for freshness on 2027-01-30.

### Seen in the documentation, not built (not approved)

- A component path holding a backslash is rejected on macOS and Linux.
- Claude Code skips servers with reserved names such as workspace.
- headersHelper runs a command; no rule reads it.
- Paths under experimental.themes and experimental.monitors are not checked by L21.
- .mcp.json entries of type sdk are skipped by Claude Code; B05 reports them.

### Limits

- L09's idea of "loaded" does not follow imports.
- The fixed copy does not remove ident, working-tree-encoding or eol lines.
- Indented Markdown code blocks still count as README words.
- The directory's word count and writing-system test are unknown.
- macOS is untested. Linux was tested on 3.14 locally; CI covers 3.11 and 3.13.
- GitHub Actions warns that two actions target Node.js 20.
- The repository is over 500 KiB (see DISTRIBUTION-PROPOSAL.md).

## Proposal: distribution artifacts

Not implemented.

### Why

The repository root is the plugin, so development files ship with it. Tracked files: 1181 KiB, of which docs/multiplatform is 647 KiB and tests 248 KiB. Without docs/multiplatform it is 533 KiB, above the 500 KiB the portal report allows publishers without Verified status (SubmitReady needs Verified for its scripts anyway).

### Artifacts

| Artifact | Contents | State today |
| - | - | - |
| Development | everything, with history | the branch |
| CLI wheel and sdist | submitready/ | wheel built and install-tested |
| Portable | submitready.pyz | scripts/build_pyz.py |
| Claude plugin | manifest, skill, scripts/preflight.py, submitready/, README, licence, privacy, changelog, icon, docs/*.md; about 285 KiB | the repository root |
| OpenAI, Antigravity, Gemini | each a thin skill or manifest around the same engine | none; needs the adapters |

### How

One script, scripts/build_dist.py, with an explicit include list for each target. It writes a new folder, then the self-check and a smoke test run on that folder. A test fails when a new tracked file is in no list and not marked development-only.

The directory reads a plugin from a Git repository, so the Claude artifact has to be committed somewhere:

| Option | For | Against |
| - | - | - |
| a) release branch written by CI (recommended) | one repository, nothing moves | the portal path must point at that branch; not checked that it can |
| b) plugin in a subfolder | no generated branch | moves files, or keeps two copies of the engine |
| c) separate distribution repository | clean history | a second repository to maintain |

### Risks

A file left off a list breaks only the artifact: the smoke test has to run from it. Saved finding ids are unaffected. Effort: small for the Claude and portable artifacts (one script and one test file), medium for release automation; each platform artifact belongs to that platform's phase.

### Phase

Claude artifact before the next portal submission; the rest in Phase 11 with CI, released in Phase 12.

## Proposal: validation profiles

Not implemented. A profile decides **which findings count towards the verdict**. `--strict-freshness` decides **whether old sources stop a pass**. They are separate and can be combined.

### Profiles

| Profile | Counts towards the exit code | For |
| - | - | - |
| standard (default) | today's behaviour: blocks 2, holds 1, incomplete 4 | normal use |
| strict | as standard, and every warning counts as a hold | CI that wants nothing open |
| documented-only | only findings with an official source that does not disagree | asking "what do the published pages say?" |

No profile hides a finding. One that does not count is still listed and marked "not counted", with their number in the verdict. Incomplete checks count in every profile.

### Backward compatibility

The default is unchanged. One option, `--profile`, and `profile=` in the API. The JSON report gains `profile` and, per finding, `counted`: schema 1.2. The summary counts and `verdict` text must say which profile ran.

### Risks

- **documented-only can pass a plugin the portal refuses.** B01 and B02 rest on community reports and would not count. The verdict must say so.
- It would also stop counting the house holds L31 (environment files) and L32 (broken configuration). I recommend that L31 counts in every profile, because the risk there is a leaked secret.
- strict will fail most real plugins: B21 and L30 warn widely.
- Three profiles multiply the test cases for verdicts and exit codes.

### Effort and phase

Small to medium: the exit code and verdict in core, the report formats, CLI, API, schema and tests. Recommended after Phase 4B, when the probes have settled B01 and B02, and before the platform adapters (Phase 5) so that each adapter gets it.

## Phase 4B handoff

Needs: the Validate results of the three probe plugins (docs in phase-02, VALIDATE-DUMMIES.md).

### Decide from the results

1. Is a command hook refused without Verified status? Is a local MCP server? Keep, downgrade or remove B01 and B02.
2. If the portal names hook types, extend B01 using readers.HOOK_TYPES. HookTypeTest pins today's behaviour and must change with it.
3. If the report names monitors, mods, workflows or allowed-tools, promote or drop B22, B23, L33, L34.
4. Record each result as portal_observed with its date; keep the community link and any conflict.

Change rules/behaviour.py and rules/catalogue.py, add BR-PORTAL links, raise RULESET_VERSION and update the pin in tests/test_contract.py.

Do not start Phase 5 until 4B is reviewed.

## Code diff

~~~~diff
diff --git a/scripts/gen_docs.py b/scripts/gen_docs.py
new file mode 100644
index 0000000..8452029
--- /dev/null
+++ b/scripts/gen_docs.py
@@ -0,0 +1,98 @@
+#!/usr/bin/env python3
+"""Write the rule reference and the source registry from the code, or check copies of them.
+
+usage: python scripts/gen_docs.py FOLDER          write rule-reference.md and source-registry.md there
+       python scripts/gen_docs.py --check FOLDER  exit 1 if the copies there differ from the code
+
+The pages are not kept in the repository: make them when you want to read them.
+"""
+import collections
+import os
+import sys
+
+sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
+
+from submitready import api                                  # noqa: E402
+from submitready.core import contract, engine, evidence, sources  # noqa: E402
+
+
+def _cell(value):
+    return str(value or "").replace("|", "\\|")
+
+
+def rule_reference():
+    rules = api.list_rules()
+    counts = collections.Counter(r["confidence"] for r in rules)
+    lines = ["# Rule reference", "",
+             "Made from the code, rule set %s. The metadata is in submitready/rules/catalogue.py."
+             % contract.RULESET_VERSION, "",
+             "%d rules. Confidence: %s." % (len(rules), ", ".join("%s %d" % (k, counts[k])
+                                                                  for k in evidence.CONFIDENCE)), "",
+             "| ID | Result | Category | Confidence | Publisher | Evidence (source: type) | Verified | Automatic fix |",
+             "| - | - | - | - | - | - | - | - |"]
+    for r in rules:
+        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
+            r["id"], engine.LABELS[r["severity"]], r["category"], r["confidence"], r["publisher_level"],
+            ", ".join("%s: %s" % (e["source_id"], e["type"]) for e in r["evidence"]), r["last_verified"],
+            r["remediation"]["automatic"]))
+    lines += ["", "## Descriptions, fixes, conflicts and limits", ""]
+    for r in rules:
+        lines += ["### %s %s" % (r["id"], r["title"]), "", r["description"], "", "Fix: %s" % r["fix"]]
+        if r["conflicts"]:
+            lines.append("Sources disagree: %s" % r["conflicts"])
+        if r["notes"]:
+            lines.append("Limits: %s" % r["notes"])
+        lines.append("")
+    return "\n".join(lines)
+
+
+def source_registry():
+    used = evidence.rules_by_source(engine.REGISTRY.values())
+    freshness = evidence.Freshness()
+    lines = ["# Source registry", "", "Made from submitready/core/sources.py. The rule lists come from the rules.", ""]
+    for s in sources.SOURCES:
+        days = freshness.interval(s)
+        lines += ["## %s: %s" % (s.id, s.title), "", "| Field | Value |", "| - | - |",
+                  "| Platform | %s |" % s.platform, "| URL | %s |" % (s.url or "none (internal)"),
+                  "| Evidence type | %s |" % s.type, "| Last checked | %s |" % s.checked,
+                  "| Review interval | %s |" % ("never stale" if days is None else "%d days (%s), due %s"
+                                                % (days, s.kind, freshness.due(s))),
+                  "| Rules (%d) | %s |" % (len(used.get(s.id, ())), ", ".join(used.get(s.id, ()))),
+                  "| Notes and conflicts | %s |" % _cell(s.notes or "none"), ""]
+    return "\n".join(lines)
+
+
+def pages():
+    api.list_rules()  # loads the rules
+    return {"rule-reference.md": rule_reference(), "source-registry.md": source_registry()}
+
+
+def main(argv):
+    check = argv[:1] == ["--check"]
+    rest = argv[1:] if check else argv
+    if len(rest) != 1 or rest[0].startswith("-"):
+        print("usage: gen_docs.py [--check] FOLDER", file=sys.stderr)
+        return 3
+    folder, differ = rest[0], []
+    if not check:
+        os.makedirs(folder, exist_ok=True)
+    for name, text in pages().items():
+        path = os.path.join(folder, name)
+        if check:
+            try:
+                with open(path, encoding="utf-8") as fh:
+                    same = fh.read() == text
+            except OSError:
+                same = False
+            if not same:
+                differ.append(name)
+        else:
+            with open(path, "w", encoding="utf-8", newline="\n") as fh:
+                fh.write(text)
+    if differ:
+        print("out of date or missing: %s" % ", ".join(differ), file=sys.stderr)
+    return 1 if differ else 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/skills/plugin-preflight/SKILL.md b/skills/plugin-preflight/SKILL.md
index b24b03d..45d99a8 100644
--- a/skills/plugin-preflight/SKILL.md
+++ b/skills/plugin-preflight/SKILL.md
@@ -31,7 +31,7 @@ them. The checker only reads the plugin. It never changes the original folder.
    not run to the end, so they are not passes.
 5. Offer a fixed copy only when the report has findings the copy can fix
    (system files, `.gitattributes` export or filter lines, a top-level `bin/`
-   folder, a missing or misplaced icon when a square image exists, a hooks entry that
+   folder, a square icon that is not yet in `.claude-plugin/`, a hooks entry that
    names `hooks/hooks.json`). Write it to a new folder that does not exist yet,
    outside the plugin folder:
 
@@ -46,6 +46,8 @@ them. The checker only reads the plugin. It never changes the original folder.
 
 ## Things to keep straight
 
+- Findings titled "provisional" or "unconfirmed" (B22 to B25, L33, L34) are warnings that rest on
+  publisher reports or policy text. Say so; they don't block.
 - Without Verified status the portal doesn't accept scripts, programs and some other files (L28).
   That comes from a portal report, not the published checklist, and SubmitReady checks only part of it.
 - Holds from rules L31 and L32 are SubmitReady's own, not the directory's. Say so.
diff --git a/submitready/core/contract.py b/submitready/core/contract.py
index 43e6488..7caebcb 100644
--- a/submitready/core/contract.py
+++ b/submitready/core/contract.py
@@ -10,7 +10,7 @@ from .. import __version__
 from .redact import redact
 
 SCHEMA_VERSION = "1.1"
-RULESET_VERSION = "2027.01.02"
+RULESET_VERSION = "2027.01.02.1"
 
 # "passed" means the local checks passed. It says nothing about the publisher or the review.
 BY_EXIT_CODE = {0: "passed", 1: "held", 2: "blocked", 3: "not_run", 4: "incomplete"}
diff --git a/submitready/core/engine.py b/submitready/core/engine.py
index 0185873..ba75cce 100644
--- a/submitready/core/engine.py
+++ b/submitready/core/engine.py
@@ -42,6 +42,12 @@ SRC_MANIFEST = "https://code.claude.com/docs/en/plugins/manifest-reference"
 SRC_BUILD = "https://claude.com/docs/plugins/build"
 SRC_ORG_SYNC = "https://claude.com/docs/plugins/org-sync"
 SRC_VERIFIED_ISSUE = "https://github.com/anthropics/claude-plugins-official/issues/7024"
+SRC_MCP = "https://code.claude.com/docs/en/mcp"
+SRC_MODS = "https://code.claude.com/docs/en/plugins/mods/reference"
+SRC_LOADING = "https://code.claude.com/docs/en/plugins/loading"
+SRC_COMPONENTS = "https://code.claude.com/docs/en/plugins/components"
+SRC_POLICY = "https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy"
+SRC_GIT_ATTRIBUTES = "https://git-scm.com/docs/gitattributes"
 SRC_HOUSE = "submitready house rule"
 SRC_VALIDATE = "developer portal Validate report"
 # Rule id -> metadata. rules/__init__.py fills it before a rule registers.
@@ -202,6 +208,11 @@ class Result:
         missed = {c["rule"]: c for c in original.incomplete()}
         for check in self.checks:
             before = missed.get(check["rule"])
+            # L09 says "what is behind x was not inspected" for entries it saw. The copy holds no link or
+            # submodule, so nothing is behind them there; what the copy does hold, its own run judges.
+            if before and check["rule"] == "L09" and all(
+                    part.startswith("what is behind ") for part in before["reason"].split("; ")):
+                continue
             if before and check["status"] not in INCOMPLETE:
                 check["status"] = before["status"]
                 check["reason"] = "in the original: %s" % before["reason"]
@@ -336,9 +347,14 @@ def run(root, options=None, rules=None, walk=False):
 
 # Small helpers shared by rule modules.
 
-def strip_code(md):
+def strip_blocks(md):
+    """Markdown without its fenced code blocks. Inline code stays."""
     md = re.sub(r"```.*?```", " ", md, flags=re.S)
-    md = re.sub(r"~~~.*?~~~", " ", md, flags=re.S)
+    return re.sub(r"~~~.*?~~~", " ", md, flags=re.S)
+
+
+def strip_code(md):
+    md = strip_blocks(md)
     return re.sub(r"`[^`\n]*`", " ", md)
 
 
diff --git a/submitready/core/evidence.py b/submitready/core/evidence.py
index 8fc4785..1ce7bd9 100644
--- a/submitready/core/evidence.py
+++ b/submitready/core/evidence.py
@@ -10,7 +10,7 @@ import datetime
 from .sources import SOURCES, Source
 
 TYPES = ("official", "portal_observed", "community", "byterive_recommendation", "inferred", "unknown")
-# See docs/multiplatform/phase-03/EVIDENCE-POLICY.md for what earns each one.
+# See docs/json-contract.md for what earns each one.
 CONFIDENCE = ("high", "medium", "low", "unknown")
 # The words "evidence_type" used before schema 1.1, which the field keeps.
 LEGACY_TYPE = {"official": "official_documentation", "portal_observed": "portal_observed",
diff --git a/submitready/core/fixcopy.py b/submitready/core/fixcopy.py
index efc5ee4..5a09154 100644
--- a/submitready/core/fixcopy.py
+++ b/submitready/core/fixcopy.py
@@ -6,8 +6,8 @@ Only fixes that can't change what the plugin does are made:
 - environment files are left out without being opened;
 - export-ignore, export-subst and filter lines are removed from .gitattributes;
 - a top-level bin/ folder moves to scripts/, and ${CLAUDE_PLUGIN_ROOT}/bin/ paths are updated;
-- the icon is copied to .claude-plugin/, an existing icon field is pointed at it, and plugin.json loses a
-  hooks entry that names hooks/hooks.json.
+- a square icon is copied to .claude-plugin/ (the icon field is never added or changed: sources disagree
+  on it), and plugin.json loses a hooks entry that names hooks/hooks.json.
 Everything else in the report needs a person to decide.
 """
 import json
@@ -148,19 +148,11 @@ def plan(root):
                 dims = images.size(img or b"")
                 if not (dims and dims[0] == dims[1] and images.is_complete(img)):
                     continue
-                target = cand
                 suffix = {"png": ".png", "jpeg": ".jpg"}.get(images.kind(img))
                 wanted = ".claude-plugin/icon%s" % suffix if suffix else cand
                 if wanted not in entries:
                     entries[wanted] = (entries[cand][0], None)
                     changes.append("copied %s to %s" % (cand, wanted))
-                    target = wanted
-                elif _read(root, entries[wanted][0]) == img:
-                    target = wanted
-                if value and value != "./" + target:
-                    manifest["icon"] = "./" + target
-                    changes.append("set icon to ./%s in plugin.json" % target)
-                    changed = True
                 break
             hooks = manifest.get("hooks")
             if isinstance(hooks, str) and hooks.lstrip("./") == "hooks/hooks.json":
diff --git a/submitready/core/sources.py b/submitready/core/sources.py
index 89d750b..412c4e2 100644
--- a/submitready/core/sources.py
+++ b/submitready/core/sources.py
@@ -31,6 +31,30 @@ SOURCES = (
            "Publishers quote portal refusals that the checklist does not state, including that the rule on "
            "hooks covers hooks of every type. One relays a support reply saying mcp_tool hooks limits are "
            "undocumented. Others report verification refused without a registered business."),
+    Source("CL-MCP", CLAUDE, "https://code.claude.com/docs/en/mcp",
+           "https://code.claude.com/docs/en/mcp", "Connect Claude Code to tools via MCP",
+           "official", "technical", "2027-01-02", None,
+           "Says what Claude Code loads. It accepts streamable-http as a name for http, which the checklist does not list."),
+    Source("CL-MODS", CLAUDE, "https://code.claude.com/docs/en/plugins/mods/reference",
+           "https://code.claude.com/docs/en/plugins/mods/reference", "Mods reference",
+           "official", "technical", "2027-01-02", None,
+           "Describes how a mod is declared. It says nothing about who may publish one."),
+    Source("CL-LOADING", CLAUDE, "https://code.claude.com/docs/en/plugins/loading",
+           "https://code.claude.com/docs/en/plugins/loading", "How plugins load",
+           "official", "technical", "2027-01-02", None,
+           "Says what is installed and what happens to links."),
+    Source("CL-COMPONENTS", CLAUDE, "https://code.claude.com/docs/en/plugins/components",
+           "https://code.claude.com/docs/en/plugins/components", "Plugin components",
+           "official", "technical", "2027-01-02", None,
+           ""),
+    Source("CL-POLICY", CLAUDE, "https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy",
+           "https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy", "Software Directory Policy",
+           "official", "policy", "2027-01-02", None,
+           "States policy, not a check. No page says the submission scan tests these sentences."),
+    Source("GIT-ATTR", "git", "https://git-scm.com/docs/gitattributes",
+           "https://git-scm.com/docs/gitattributes", "Git attributes",
+           "official", "format", "2027-01-02", None,
+           "Says which attributes rewrite contents. It says nothing about the directory."),
     Source("BR-PORTAL", CLAUDE, "developer portal Validate report", "https://claude.ai/directory/manage",
            "Byterive's own Validate report", "portal_observed", "policy", "2026-12-31", None,
            "One report, of one plugin, by an organization without Verified status. Needs the portal to "
diff --git a/submitready/rules/__init__.py b/submitready/rules/__init__.py
index 1f59228..f230432 100644
--- a/submitready/rules/__init__.py
+++ b/submitready/rules/__init__.py
@@ -6,7 +6,7 @@ from .catalogue import META
 
 engine.CATALOGUE.update(META)
 
-MODULES = ("layout", "manifest", "components", "behaviour", "packages", "disclosure", "restricted", "config", "inputs")
+MODULES = ("layout", "manifest", "components", "behaviour", "packages", "disclosure", "restricted", "config", "advisory", "inputs")
 
 
 def load():
diff --git a/submitready/rules/advisory.py b/submitready/rules/advisory.py
new file mode 100644
index 0000000..8cbb2c1
--- /dev/null
+++ b/submitready/rules/advisory.py
@@ -0,0 +1,135 @@
+"""Provisional advisory rules (B22-B25, L33-L34). Every finding is a warning: none of them blocks.
+
+Each rests on a community report, or on a policy sentence that no page turns into a submission check.
+"""
+import re
+
+from ..core import configs
+from ..core.engine import SRC_POLICY, SRC_VERIFIED_ISSUE, found, rule
+from .common import _paths
+from .readers import (LOCKFILES, _run_text, allowed_tools, hook_entries, hook_type, mcp_servers,
+                      readme_text, run_sources)
+
+HOOKS_FILE = "hooks/hooks.json"
+MANIFEST = ".claude-plugin/plugin.json"
+
+
+def _unverified(ctx):
+    return not ctx.options.verified
+
+
+def _installs_from_lockfile(ctx):
+    return ctx.exists("package.json") and any(ctx.exists(l) for l in LOCKFILES)
+
+
+def _experimental(ctx):
+    value = (ctx.manifest or {}).get("experimental")
+    return value if isinstance(value, dict) else {}
+
+
+@rule("B22", "Pre-approved tools beyond the read tools (unconfirmed)", "warning", SRC_VERIFIED_ISSUE,
+      "Without Verified status, consider limiting allowed-tools to Read, Grep, Glob and LS. Only publisher reports "
+      "ask for this where the plugin installs nothing.",
+      applies=lambda ctx: _unverified(ctx) and not _installs_from_lockfile(ctx))
+def approved_tools_without_install(ctx):
+    for rel, other in allowed_tools(ctx):
+        yield found("allowed-tools", "%s pre-approves %s; publishers report a refusal without Verified status "
+                    "(unconfirmed)" % (rel, ", ".join(other)), rel)
+
+
+@rule("B23", "Monitor (provisional)", "warning", SRC_VERIFIED_ISSUE,
+      "A monitor runs a command on the user's machine. Without Verified status, consider leaving it out.",
+      applies=_unverified)
+def monitors(ctx):
+    why = "a publisher reports that the portal refused a monitor without Verified status (unconfirmed)"
+    if ctx.exists("monitors/monitors.json"):
+        yield found("file", "monitors/monitors.json declares monitors; %s" % why, "monitors/monitors.json")
+    declared = _experimental(ctx).get("monitors") or (ctx.manifest or {}).get("monitors")
+    if declared and list(_paths(declared)) != ["./monitors/monitors.json"]:
+        yield found("manifest", "plugin.json declares monitors; %s" % why, MANIFEST)
+
+
+@rule("B24", "Text or command that fetches what Claude then follows (provisional)", "warning", SRC_POLICY,
+      "Ship the instructions and code in the plugin. The directory policy bars software that directs Claude to "
+      "pull behavioral instructions from outside sources and execute them.")
+def runtime_fetch(ctx):
+    for rel in ctx.files:
+        if not (rel.endswith(".md") and rel.startswith(("skills/", "commands/", "agents/"))):
+            continue
+        for n, line in enumerate((ctx.text(rel) or "").splitlines(), 1):
+            if FETCH_INSTRUCTIONS.search(line):
+                yield found("instructions", "line %d tells Claude to fetch instructions from an address" % n, rel,
+                            line=n)
+    for where, text, tag in run_sources(ctx):
+        src = where.split(" (")[0]
+        if PIPED_DOWNLOAD.search(_run_text(where, text)):
+            yield found("piped:%s" % tag, "%s pipes a download into an interpreter" % where, src)
+
+
+VERB = r"(?:fetch|download|retrieve|load|read|get|pull)"
+WHAT = r"(?:instructions?|prompts?|rules|guidelines|playbook|system prompt)"
+FETCH_INSTRUCTIONS = re.compile(r"(?i)\b%s\b[^.\n]{0,60}\b%s\b[^\n]{0,80}https?://|"
+                                r"\b%s\b[^\n]{0,80}https?://\S+[^\n]{0,60}\b(?:follow|obey|execute|apply)\b"
+                                % (VERB, WHAT, VERB))
+PIPED_DOWNLOAD = re.compile(r"(?i)\b(curl|wget|iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^\n;&]*\|\s*"
+                            r"(sudo\s+)?(sh|bash|zsh|python3?|node|ruby|perl|iex|Invoke-Expression)\b")
+LOCAL_HOST = re.compile(r"(?i)^(https?|wss?)://(localhost|127\.0\.0\.1|\[::1\])([:/]|$)")
+
+
+def _remote_connections(ctx):
+    """Names of the remote servers and HTTP hooks the plugin declares."""
+    names = []
+    for src, name, cfg in mcp_servers(ctx):
+        if isinstance(cfg, dict) and "command" not in cfg and "url" in cfg \
+                and not LOCAL_HOST.match(str(cfg.get("url"))):
+            names.append("server %s" % name)
+    names += ["an HTTP hook (%s)" % event for src, event, h in hook_entries(ctx) if hook_type(h) == "http"]
+    return names
+
+
+@rule("B25", "Remote service without a privacy policy link (provisional)", "warning", SRC_POLICY,
+      "Set privacyPolicyUrl in plugin.json to an https:// page that says what is collected, used and kept, or link "
+      "it from the README.")
+def privacy_policy(ctx):
+    names = _remote_connections(ctx)
+    if not names or str((ctx.manifest or {}).get("privacyPolicyUrl", "")).startswith("https://"):
+        return
+    readme = readme_text(ctx)
+    if readme is None:
+        return
+    if re.search(r"(?i)privacy[^\n]{0,120}https://|https://\S*privacy", readme):
+        return
+    yield found("no-link", "the plugin connects to %s and gives no privacy policy link"
+                % ", ".join(names[:3]), MANIFEST)
+
+
+@rule("L33", "Mod (provisional)", "warning", SRC_VERIFIED_ISSUE,
+      "Without Verified status, consider leaving the hooks modules out: publishers report the portal refuses mods.",
+      applies=_unverified)
+def mods(ctx):
+    why = "publishers report that the portal refuses mods without Verified status (the checklist does not say so)"
+    configs.mark(ctx, "hooks")  # a hook file that can't be read may name a module
+    raw = (ctx.manifest or {}).get("hooks")
+    items = raw if isinstance(raw, list) else [raw]
+    named = [configs.normalize(i) for i in items if isinstance(i, str) and i.lower().endswith(".json")]
+    for rel in dict.fromkeys([HOOKS_FILE] + [n for n in named if n]):
+        if not ctx.exists(rel):
+            continue
+        value, error = ctx.json_file(rel)
+        if error is None and isinstance(value, dict) and value.get("modules"):
+            yield found("hooks-file" if rel == HOOKS_FILE else "hooks-file:%s" % rel,
+                        "%s loads a hooks module; %s" % (rel, why), rel)
+    for item in items:
+        if isinstance(item, dict) and item.get("modules"):
+            yield found("manifest", "plugin.json loads a hooks module; %s" % why, MANIFEST)
+
+
+@rule("L34", "Workflows (provisional)", "warning", SRC_VERIFIED_ISSUE,
+      "Without Verified status, consider leaving workflows out: a publisher reports the portal refused them.",
+      applies=_unverified)
+def workflows(ctx):
+    why = "a publisher reports that the portal refused workflows without Verified status (unconfirmed)"
+    if any(f.startswith("workflows/") for f in ctx.files):
+        yield found("folder", "the plugin has a workflows/ folder; %s" % why, "workflows/")
+    elif (ctx.manifest or {}).get("workflows"):
+        yield found("manifest", "plugin.json names workflows; %s" % why, MANIFEST)
diff --git a/submitready/rules/behaviour.py b/submitready/rules/behaviour.py
index 9452816..9ef0d1d 100644
--- a/submitready/rules/behaviour.py
+++ b/submitready/rules/behaviour.py
@@ -8,10 +8,11 @@ import posixpath
 import re
 
 from ..core.engine import SRC_CHECKLIST, SRC_VERIFIED_ISSUE, found, rule
+from ..core.evidence import Basis
 from ..core.redact import redact
 # The readers are also importable from here, where they used to be defined.
-from .readers import (LOCKFILES, SCRIPT_EXT, SHELL_EXT, _code_lines, _run_text, bang_lines, has_servers,
-                      hook_entries, mcp_servers, readme_text, run_sources, script_files, server_args,
+from .readers import (HOOK_TYPES, LOCKFILES, SCRIPT_EXT, SHELL_EXT, _code_lines, _run_text, bang_lines, has_servers,
+                      hook_entries, hook_type, mcp_servers, readme_text, run_sources, script_files, server_args,
                       server_command)
 from .packages import INSTALL_RE, LAUNCHER_RE
 
@@ -24,7 +25,7 @@ ALLOWED_VARS = re.compile(r"^\$\{(CLAUDE_PLUGIN_ROOT|user_config\.[A-Za-z0-9_]+)
       "a skill step or an opt-in script the README explains. With Verified status, run with --verified.")
 def command_hooks(ctx):
     for src, event, h in hook_entries(ctx):
-        if h.get("type", "command") == "command":
+        if hook_type(h) == "command":
             cmd = redact(str(h.get("command", "")))[:80]
             if ctx.options.verified:
                 yield found("hook:%s:%s" % (event, cmd), "%s hook runs %s; allowed for Verified organizations" % (event, cmd),
@@ -55,7 +56,7 @@ def local_servers(ctx):
 def command_paths(ctx):
     commands = []
     for src, event, h in hook_entries(ctx):
-        if h.get("type", "command") == "command" and h.get("command"):
+        if hook_type(h) == "command" and h.get("command"):
             commands.append((src, str(h["command"])))
     for src, name, cfg in mcp_servers(ctx):
         cmd = server_command(cfg)
@@ -106,7 +107,11 @@ def mcp_config(ctx):
         if url is None:
             yield found("no-command-or-url:%s" % name, "server %s has neither command nor url" % name, src)
             continue
-        if cfg.get("type") not in ("http", "sse", "ws"):
+        if cfg.get("type") == "streamable-http":
+            yield found("type:%s" % name, "server %s has type streamable-http, which Claude Code accepts as another name "
+                        "for http; the checklist lists only http, sse and ws, so write http" % name, src,
+                        basis=Basis(SRC_CHECKLIST, None, "medium"))
+        elif cfg.get("type") not in ("http", "sse", "ws"):
             yield found("type:%s" % name, "server %s needs a type of http, sse or ws" % name, src)
         if not (url == "" or str(url).startswith(("https://", "wss://"))
                 or re.fullmatch(r"\$\{user_config\.[A-Za-z0-9_]+\}", str(url))):
@@ -146,7 +151,7 @@ def server_through_shell(ctx):
 def not_followed(ctx):
     commands = []
     for src, event, h in hook_entries(ctx):
-        if h.get("type", "command") == "command" and h.get("command"):
+        if hook_type(h) == "command" and h.get("command"):
             commands.append((src, str(h["command"])))
     for src, name, cfg in mcp_servers(ctx):
         cmd = server_command(cfg)
diff --git a/submitready/rules/catalogue.py b/submitready/rules/catalogue.py
index 5ac41be..47dce84 100644
--- a/submitready/rules/catalogue.py
+++ b/submitready/rules/catalogue.py
@@ -7,7 +7,8 @@ with its sources. "publisher" is not_verified where the result is only for publi
 status; "verified_effect" says what a Verified publisher gets where that differs.
 """
 from ..core.evidence import Basis
-from ..core.engine import SRC_CHECKLIST, SRC_MANIFEST, SRC_ORG_SYNC, SRC_VALIDATE, SRC_VERIFIED_ISSUE
+from ..core.engine import (SRC_CHECKLIST, SRC_COMPONENTS, SRC_GIT_ATTRIBUTES, SRC_LOADING, SRC_MANIFEST, SRC_MCP,
+                           SRC_MODS, SRC_ORG_SYNC, SRC_VALIDATE, SRC_VERIFIED_ISSUE)
 
 READ = "2027-01-02"  # compared with the official pages and the community issue as read that day
 SEEN = "2026-12-31"  # rests on the portal report of that day, not seen again since
@@ -39,36 +40,45 @@ _meta("L05", "layout", "high", "rename", "A file name is not valid on both Windo
 _meta("L06", "layout", "high", "rename", "Two names differ only by capital letters.")
 _meta("L07", "layout", "high", "move", "A folder on the path to the plugin has characters outside letters, digits, "
       "dots, hyphens and underscores.", notes="The portal path's capitals are not checked.")
-_meta("L08", "layout", "high", "edit", "A .gitattributes file sets export-ignore, export-subst or a filter.",
-      automatic="conditional", notes="Other attributes that rewrite contents are not checked.")
+_meta("L08", "layout", "high", "edit", "A .gitattributes file sets export-ignore, export-subst, a filter or another "
+      "attribute that rewrites contents.", automatic="conditional", also=[Basis(SRC_GIT_ATTRIBUTES)],
+      notes="The checklist names export-ignore, export-subst and filter. That ident, working-tree-encoding (stops) and "
+            "eol=crlf (warning) count as rewriting is read from Git's documentation and rated low. text=auto and eol=lf "
+            "are not reported. The fixed copy removes only export and filter lines.")
 _meta("L09", "files", "medium", "replace", "A symbolic link, junction, submodule or Git LFS pointer is committed.",
-      automatic="conditional",
-      notes="The checklist blocks only where the plugin loads the entry and warns elsewhere; SubmitReady blocks every "
-            "one.")
+      automatic="conditional", also=[Basis(SRC_LOADING)],
+      notes="Blocks where the plugin loads the entry: component folders and files, paths plugin.json names and paths "
+            "read through CLAUDE_PLUGIN_ROOT. Warns elsewhere. Which entries load is SubmitReady's reading, and a file "
+            "that a running script imports by itself is not followed. Where the content was not inspected, the check "
+            "counts as incomplete. Links are read, never followed.")
 _meta("L10", "files", "high", "remove", "A file is 5 MiB or larger.")
 _meta("L11", "files", "high", "remove", "The repository is too large or holds too many files and folders.",
       notes="The 50 MiB archive limit is estimated from unpacked size.")
 _meta("L12", "files", "high", "review", "A file that is not an image or font is 256 KiB or larger.")
 _meta("L13", "files", "high", "remove", "The plugin has more than 512 files.")
 _meta("L14", "files", "high", "remove", "A file is not text, a whole PNG, JPEG, GIF or WebP image, or a font.",
-      notes="Portal text quoted in the community issue lists ICO among accepted images; the checklist holds .ico, so "
-            "that finding is rated medium.")
-_meta("L15", "documentation", "medium", "edit", "There is no README of at least 40 words outside code.",
-      notes="SubmitReady also leaves out inline code, which the checklist does not mention.")
+      notes="The checklist holds .ico. Portal text quoted in the community issue lists ICO among images in its rule for "
+            "publishers without Verified status, which is another rule, so .ico is still held and rated medium.")
+_meta("L15", "documentation", "medium", "edit", "There is no README of at least 40 words outside code blocks.",
+      notes="Inline code counts: the checklist leaves out only code blocks. Comments and link addresses are counted, and "
+            "a README that reaches 40 only with them gets a warning. Japanese or Chinese text without spaces that "
+            "would pass at two characters a word is held, because the counting method is not documented.")
 _meta("L16", "documentation", "high", "add", "There is no LICENSE file and no license field.")
 _meta("L17", "manifest", "medium", "edit", "The listing icon is missing, unreadable, not square or not where "
-      "expected.", automatic="conditional", also=[Basis(SRC_VALIDATE)],
+      "expected.", automatic="conditional", also=[Basis(SRC_VALIDATE), Basis(SRC_VERIFIED_ISSUE, conflicts=True)],
+      conflicts="The reference lists icon as a listing field; one publisher reports the portal flagging the field itself.",
       notes="The reference asks for an image path. That a missing or non-square icon matters is Byterive's advice; the "
-            "expected location comes from one portal report. One publisher reports that the portal flagged the icon "
-            "field itself and accepted only .claude-plugin/icon.png with no field.")
+            "expected location comes from one portal report. The fixed copy copies the image there and never adds or "
+            "changes the icon field.")
 _meta("L18", "manifest", "medium", "edit", "The plugin name breaks the pattern, is reserved or is only generic words.",
       also=[Basis(SRC_MANIFEST)], notes="The list of generic words is SubmitReady's own.")
 _meta("L19", "manifest", "medium", "edit", "displayName or author.name holds invisible characters or mixes writing "
-      "systems.", notes="Mixed scripts are judged by Unicode names, so a name in Japanese can be flagged.")
+      "systems.", notes="Writing systems are judged by Unicode names. Han with kana, hangul or bopomofo counts as one "
+            "system. Latin beside one of those is a warning, our reading of one writing system.")
 _meta("L20", "manifest", "high", "edit", "A component key is misspelled or sits inside experimental.")
 _meta("L21", "manifest", "high", "edit", "A component path climbs out, is absolute or does not start with ./.",
       also=[Basis(SRC_MANIFEST)],
-      notes="The reference lets mcpServers name an https:// bundle; SubmitReady still reports it, rated medium.")
+      notes="An https:// bundle in mcpServers is allowed here, as the reference allows it; B06 reports the bundle.")
 _meta("L22", "manifest", "high", "edit", "description, version or author is not set.")
 _meta("L23", "manifest", "medium", "edit", "A listing link is not https.",
       notes="The reference asks for https in four fields; homepage is SubmitReady's addition. The warning is our "
@@ -87,12 +97,13 @@ _meta("L28", "files", "medium", "remove", "A file type or size the portal accept
       "organizations.", also=[Basis(SRC_CHECKLIST, conflicts=True), Basis(SRC_VERIFIED_ISSUE)], publisher="not_verified",
       verified=SEEN, verified_effect="the rule is not run", conflicts=REFUSED_NOT_HELD,
       notes="The categories are rebuilt from one report; portal text quoted in the community issue matches them.")
-_meta("L29", "manifest", "high", "review", "plugin.json has a field Claude Code does not recognize.",
-      also=[Basis(SRC_MANIFEST)])
+_meta("L29", "manifest", "high", "review", "plugin.json has a field Claude Code does not recognize, or one in a place "
+      "it no longer belongs.", also=[Basis(SRC_MANIFEST)],
+      notes="Listing fields and top-level themes and monitors are notes.")
 _meta("L30", "manifest", "medium", "review", "plugin.json has the icon field, which only the directory reads.",
-      also=[Basis(SRC_MANIFEST)], verified=SEEN,
+      also=[Basis(SRC_MANIFEST), Basis(SRC_VERIFIED_ISSUE, conflicts=True)], verified=SEEN, conflicts="The reference lists icon as a listing field; one publisher reports the portal flagging the field itself.",
       notes="The reference says claude plugin validate (2.1.281 on) does not report this field, so the warning rests "
-            "on the portal report alone.")
+            "on reports.")
 _meta("L31", "files", "high", "remove", "An environment file, found by its name and never opened.", automatic="yes")
 _meta("L32", "configuration", "high", "edit", "A configuration file the plugin names is missing, unreadable, "
       "unsupported or invalid.")
@@ -109,7 +120,10 @@ _meta("B02", "mcp", "low", "replace", "The plugin has an MCP server that runs on
 _meta("B03", "hooks", "medium", "edit", "A hook or server command uses another variable, a substitution, a wildcard "
       "or an inline program.", notes="Wildcards are found by pattern, so an argument holding ? or * can be flagged.")
 _meta("B04", "hooks", "high", "edit", "A command or script climbs above ${CLAUDE_PLUGIN_ROOT}.")
-_meta("B05", "mcp", "high", "edit", "An MCP server entry is invalid or its remote address is not https.")
+_meta("B05", "mcp", "high", "edit", "An MCP server entry is invalid or its remote address is not https.",
+      also=[Basis(SRC_MCP)],
+      notes="The checklist lists the types http, sse and ws. Claude Code also loads streamable-http, which is still "
+            "reported, rated medium. Entries of type sdk, which Claude Code skips, are not treated specially.")
 _meta("B06", "mcp", "high", "replace", "An MCP server is declared as a .mcpb or .dxt bundle.")
 _meta("B07", "mcp", "high", "edit", "An MCP server starts through a shell or a package script.")
 _meta("B08", "hooks", "medium", "edit", "A hook or server runs something the validator may not follow.",
@@ -120,7 +134,8 @@ _meta("B09", "packages", "medium", "edit", "A launcher runs a package that is un
       "status.", verified_effect="a pinned package is held instead of blocked",
       notes="That a pinned package blocks without Verified status is inferred. Launchers are found by pattern.")
 _meta("B10", "packages", "medium", "remove", "Something the plugin runs installs packages or fetches code.",
-      notes="The checklist states the refusal for Verified organizations; applying it to all is our reading.")
+      notes="The checklist states the refusal for Verified organizations. Without Verified status the same result is "
+            "marked inferred: only Verified organizations may run packages at all.")
 _meta("B11", "packages", "medium", "review", "A root lockfile makes Claude Code install packages.",
       also=[Basis(SRC_VERIFIED_ISSUE, conflicts=True)], conflicts=REFUSED_NOT_HELD)
 _meta("B12", "packages", "medium", "remove", "A package-manager settings file is in the plugin.",
@@ -138,8 +153,27 @@ _meta("B17", "disclosure", "low", "edit", "The README does not name a script, ho
       notes="Naming each script file is Byterive's advice; the checklist asks to describe what runs.")
 _meta("B18", "hooks", "high", "edit", "hooks/hooks.json is invalid or an HTTP hook is not https.",
       notes="Hook event and type names are not checked.")
-_meta("B19", "mcp", "medium", "edit", "A server sets an environment variable that changes how packages run.",
-      notes="The checklist says this for pinned lockfile servers; SubmitReady warns for every server.")
-_meta("B20", "packages", "high", "edit", "A skill or command pre-approves more than read tools beside an install.")
+_meta("B19", "mcp", "medium", "edit", "A server started with npx or uv run sets an environment variable that changes "
+      "how packages run.", notes="The checklist states this for those two forms. Other servers are not reported.")
+_meta("B20", "packages", "high", "edit", "A skill or command pre-approves more than read tools beside an install.",
+      notes="The checklist states this for npm lockfiles; for a bun lockfile it is marked inferred. The wider claim, "
+            "that it applies without an install, is rule B22.")
 _meta("B21", "policy", "low", "edit", "Text holds words the directory's policy check may match.",
       verified=SEEN, notes="The word patterns are rebuilt from one report.")
+
+# ---- provisional advisories
+_meta("B22", "packages", "low", "review", "A skill or command pre-approves more than read tools, with no install.",
+      publisher="not_verified", verified_effect="the rule is not run", notes="Publisher reports only. Provisional.")
+_meta("B23", "configuration", "low", "review", "The plugin declares a monitor.", also=[Basis(SRC_COMPONENTS)], publisher="not_verified", verified_effect="the rule is not run",
+      notes="One publisher report. Provisional.")
+_meta("B24", "disclosure", "low", "edit", "A skill or command fetches instructions, or a download is piped into an "
+      "interpreter.", notes="From the directory policy, found by pattern: it misses most rewordings and can flag an "
+      "example. Data downloads are not reported. Provisional.")
+_meta("B25", "disclosure", "medium", "add", "A remote server or HTTP hook, and no privacy policy link.",
+      notes="The policy asks for the link; that no link is visible to a local check is not proof there is none. "
+            "Scripts that use the network are not counted. Provisional.")
+_meta("L33", "hooks", "low", "review", "The plugin ships a mod.",
+      also=[Basis(SRC_MODS), Basis(SRC_CHECKLIST, conflicts=True)], publisher="not_verified", verified_effect="the rule is not run",
+      conflicts="The checklist accepts a modules array in hooks.json; publishers report mods refused without Verified "
+                "status.", notes="Provisional.")
+_meta("L34", "layout", "low", "review", "The plugin has workflows.", publisher="not_verified", verified_effect="the rule is not run", notes="One publisher report. Provisional.")
diff --git a/submitready/rules/config.py b/submitready/rules/config.py
index 49ca948..2657d88 100644
--- a/submitready/rules/config.py
+++ b/submitready/rules/config.py
@@ -6,13 +6,12 @@ import os
 import re
 
 from ..core import configs
-from ..core.engine import SRC_CHECKLIST, SRC_VALIDATE, found, rule
+from ..core.engine import SRC_CHECKLIST, SRC_MANIFEST, SRC_VALIDATE, found, rule
 from ..core.evidence import Basis
-from .behaviour import LOCKFILES, has_servers, mcp_servers
-from .layout import COMPONENT_KEYS, KNOWN_KEYS
+from .common import COMPONENT_KEYS, KNOWN_KEYS
+from .readers import LOCKFILES, allowed_tools, has_servers, mcp_servers, server_args
 
 ENV_PREFIXES = ("NODE_", "NPM_CONFIG_", "BUN_", "UV_", "PYTHON")
-READ_ONLY_TOOLS = {"Read", "Grep", "Glob", "LS"}
 LISTING_ONLY = {"documentationUrl", "supportUrl", "privacyPolicyUrl", "termsOfServiceUrl"}
 
 
@@ -40,13 +39,24 @@ def hooks_file(ctx):
                     yield found("http-url:%s" % event, "%s HTTP hook URL is not https" % event, rel)
 
 
+def _runs_a_package(cfg):
+    """A server started with npx or uv run: the two forms the checklist's env rule is written for."""
+    if not isinstance(cfg, dict):
+        return False
+    name = str(cfg.get("command", "")).replace("\\", "/").split("/")[-1].lower()
+    return name in ("npx", "npx.cmd") or (name in ("uv", "uv.exe") and server_args(cfg)[:1] == ["run"])
+
+
 @rule("B19", "Server environment changes how packages run", "warning", SRC_CHECKLIST,
-      "Keep PATH and variables starting with NODE_, NPM_CONFIG_, BUN_, UV_ or PYTHON out of the server's env.",
+      "For a server started with npx or uv run, keep PATH and variables starting with NODE_, NPM_CONFIG_, BUN_, "
+      "UV_ or PYTHON out of its env.",
       applies=has_servers)
 def server_env(ctx):
     configs.mark(ctx, "env")
     for src, name, cfg in mcp_servers(ctx):
-        env = cfg.get("env") if isinstance(cfg, dict) else None
+        if not _runs_a_package(cfg):
+            continue
+        env = cfg.get("env")
         for key in env if isinstance(env, dict) else ():
             if key == "PATH" or key.startswith(ENV_PREFIXES):
                 yield found("env:%s:%s" % (name, key), "server %s sets %s" % (name, key), src)
@@ -58,19 +68,11 @@ def server_env(ctx):
 def approved_tools(ctx):
     if not (ctx.exists("package.json") and any(ctx.exists(l) for l in LOCKFILES)):
         return
-    for rel in ctx.files:
-        if not (rel.startswith(("skills/", "commands/")) and rel.endswith(".md")):
-            continue
-        parts = (ctx.text(rel) or "").split("---", 2)
-        if len(parts) < 3 or parts[0].strip():
-            continue
-        match = re.search(r"(?m)^allowed-tools:[ \t]*(.*(?:\n[ \t]+-.*)*)", parts[1])
-        if not match:
-            continue
-        tools = re.findall(r"[A-Za-z_][\w-]*(?:\([^)]*\))?", match.group(1))
-        other = [t for t in tools if t not in READ_ONLY_TOOLS]
-        if other:
-            yield found("allowed-tools", "%s pre-approves %s" % (rel, ", ".join(other)), rel)
+    # The checklist states this for npm lockfiles. For a bun lockfile it is our reading.
+    npm = any(ctx.exists(l) for l in ("package-lock.json", "npm-shrinkwrap.json"))
+    basis = None if npm else Basis(SRC_CHECKLIST, "inferred", "low")
+    for rel, other in allowed_tools(ctx):
+        yield found("allowed-tools", "%s pre-approves %s" % (rel, ", ".join(other)), rel, basis=basis)
 
 
 @rule("L29", "Unrecognized field in plugin.json", "warning", SRC_VALIDATE,
@@ -82,13 +84,17 @@ def unrecognized_fields(ctx):
     for key in ctx.manifest or {}:
         if key in LISTING_ONLY:
             yield found("listing:%s" % key, "%s is a listing field that only the directory reads" % key,
-                        ".claude-plugin/plugin.json", basis=Basis(SRC_VALIDATE, None, "medium"))
+                        ".claude-plugin/plugin.json", "note", basis=SRC_MANIFEST)
+        elif key in ("themes", "monitors"):
+            yield found("top-level:%s" % key, "%s belongs under experimental; at the top level it still loads, and "
+                        "claude plugin validate warns" % key, ".claude-plugin/plugin.json", "note", basis=SRC_MANIFEST)
         elif key not in KNOWN_KEYS and squash(key) not in components:
             yield found("unknown:%s" % key, "plugin.json has an unrecognized field: %s" % key, ".claude-plugin/plugin.json")
 
 
 @rule("L30", "Field from another tool's manifest", "warning", SRC_VALIDATE,
-      "No action needed: the directory reads icon for the listing, and Claude Code ignores it.")
+      "Nothing is required: the reference lists icon for the listing. One publisher reports the portal flagging the "
+      "field; if yours does, delete it and keep the file at .claude-plugin/icon.png.")
 def directory_icon_field(ctx):
     if "icon" in (ctx.manifest or {}):
         yield found("icon-field", "the directory reads icon for the listing; Claude Code ignores it",
diff --git a/submitready/rules/layout.py b/submitready/rules/layout.py
index e58e9e2..1dd2a86 100644
--- a/submitready/rules/layout.py
+++ b/submitready/rules/layout.py
@@ -4,6 +4,7 @@ Each rule says what the plugin directory checks before it lists a plugin, in
 our own words, with the page it comes from.
 """
 import os
+import posixpath
 import re
 import stat
 import subprocess
@@ -15,7 +16,8 @@ from ..core.evidence import Basis
 # The shared names are also importable from here, where they used to be defined.
 from .common import (COMPONENT_DIRS, COMPONENT_KEYS, EXPERIMENTAL_KEYS, KIB, KNOWN_KEYS, LFS_POINTER, LICENSE_NAMES,
                      LISTING_URLS, MAX_ANY_FILE, MAX_TEXT_FILE, MIB, README_NAMES, SYSTEM_DIRS, SYSTEM_FILES, _ext,
-                     _needs_git)
+                     _needs_git, _paths)
+from .readers import run_sources
 
 MAX_FILES = 512
 MAX_REPO_PACKED = 50 * MIB      # GitHub archive size; we can only estimate it from file sizes
@@ -157,25 +159,104 @@ def gitattributes(ctx):
                 yield found(attr, "line %d sets %s" % (n, attr), where, line=n)
         if re.search(r"(^|\s)filter=", code):
             yield found("filter", "line %d sets a filter, which rewrites file contents" % n, where, line=n)
+        # The checklist says "other attributes that rewrite file contents" without naming them. These are the
+        # ones Git's documentation describes as rewriting. Unset forms, text=auto and eol=lf are not reported.
+        for token in code.split()[1:]:
+            if token == "ident" or token.startswith("working-tree-encoding="):
+                attr = token.split("=")[0]
+                yield found(attr, "line %d sets %s, which rewrites file contents" % (n, attr), where, line=n,
+                            basis=Basis(SRC_CHECKLIST, "inferred", "low"))
+            elif token == "eol=crlf":
+                yield found("eol-crlf", "line %d sets eol=crlf, which changes line endings on the way out" % n, where,
+                            line=n, severity="warning", basis=Basis(SRC_CHECKLIST, "inferred", "low"))
+
+
+LOADED_FOLDERS = tuple(COMPONENT_DIRS) + (".claude-plugin",)
+LOADED_FILES = (".mcp.json", ".lsp.json", "SKILL.md") + README_NAMES + LICENSE_NAMES
+ROOT_USE_RE = re.compile(r"\$\{?CLAUDE_PLUGIN_ROOT\}?/([^\s\"'`)\]]+)")
+
+
+def _named_paths(ctx):
+    """Paths plugin.json names as components, and paths that commands, skills and scripts read from the plugin."""
+    m = ctx.manifest or {}
+    exp = m.get("experimental") if isinstance(m.get("experimental"), dict) else {}
+    values = [m.get(k) for k in COMPONENT_KEYS + ("icon", "themes", "monitors")]
+    values += [exp.get("themes"), exp.get("monitors")]
+    named = [p for v in values for p in _paths(v) if "://" not in p]
+    texts = [text for _, text, _ in run_sources(ctx)]
+    for rel in ctx.files:
+        if rel.startswith(("skills/", "commands/", "agents/")) and rel.endswith(".md"):
+            texts.append(ctx.text(rel) or "")
+    named += [p for text in texts for p in ROOT_USE_RE.findall(text)]
+    return {posixpath.normpath(p.replace("\\", "/")).rstrip(".,:;") for p in named} - {".", ""}
+
+
+def _loaded(rel, named):
+    """Would Claude Code load or run what is at rel?"""
+    if rel in LOADED_FILES or any(rel == d or rel.startswith(d + "/") for d in LOADED_FOLDERS):
+        return True
+    return any(rel == p or rel.startswith(p + "/") or p.startswith(rel + "/") for p in named)
+
+
+def _inside(ctx, rel):
+    """Where a link points, read from the link itself without following it: is that a file of the plugin?
+
+    Only a relative target counts. An absolute one names this machine's checkout and breaks everywhere else."""
+    try:
+        target = os.readlink(os.path.join(ctx.root, rel))
+    except OSError:
+        return False
+    if os.path.isabs(target) or os.path.splitdrive(target)[0]:
+        return False
+    base = os.path.dirname(os.path.join(ctx.root, rel))
+    full = os.path.normcase(os.path.normpath(os.path.join(base, target)))
+    root = os.path.normcase(os.path.normpath(ctx.root))
+    if not full.startswith(root + os.sep):
+        return False
+    inner = os.path.relpath(full, root).replace(os.sep, "/")
+    inner = os.path.normcase(inner).replace(os.sep, "/")
+    held = [os.path.normcase(f).replace(os.sep, "/") for f in ctx.files if f not in ctx.layout.links]
+    return any(f == inner or f.startswith(inner + "/") for f in held)
+
+
+def _gitmodule_paths(ctx):
+    """The submodule folders .gitmodules names: all that shows of them outside a Git checkout."""
+    text = ctx.text(".gitmodules") if ctx.exists(".gitmodules") else None
+    found_paths = re.findall(r"(?m)^[ \t]*path[ \t]*=[ \t]*(.+?)[ \t]*$", text or "")
+    return [posixpath.normpath(p.strip('"')) for p in found_paths]
 
 
 @rule("L09", "Link, submodule or Git LFS pointer", "block", SRC_CHECKLIST,
       "Commit the real file or folder in its place. The fixed copy skips links and reports them.")
 def links_and_pointers(ctx):
     _needs_git(ctx)  # submodules are only found through git
+    entries = []
     for rel in sorted(ctx.layout.links):
         junction = layout.is_junction(os.path.join(ctx.root, rel))
-        yield found("link", "this is a %s" % ("Windows junction, a kind of link" if junction else "symbolic link"), rel)
-    for rel in ctx.layout.submodules:
-        yield found("submodule", "this is a Git submodule", rel)
-    if ctx.exists(".gitmodules"):
-        yield found("gitmodules", "the plugin has a .gitmodules file", ".gitmodules")
+        entries.append(("link", "this is a %s" % ("Windows junction, a kind of link" if junction
+                                                  else "symbolic link"), rel))
+    entries += [("submodule", "this is a Git submodule", rel) for rel in ctx.layout.submodules]
+    entries += [("submodule", ".gitmodules names this as a Git submodule", rel) for rel in _gitmodule_paths(ctx)
+                if rel not in ctx.layout.submodules]
     for rel in ctx.files:
         if rel in ctx.layout.links:
             continue
         data = ctx.data(rel)
         if data is not None and len(data) < 1024 and data.startswith(LFS_POINTER):
-            yield found("lfs-pointer", "this is a Git LFS pointer, not the file", rel)
+            entries.append(("lfs-pointer", "this is a Git LFS pointer, not the file", rel))
+    named = _named_paths(ctx) if entries else set()
+    for key, what, rel in entries:
+        if _loaded(rel, named):
+            yield found(key, "%s, and the plugin loads it" % what, rel)
+        elif key == "link" and _inside(ctx, rel):
+            yield found(key, "%s to a file of the plugin; nothing listed as loaded uses it" % what, rel,
+                        severity="warning")
+        else:
+            ctx.incomplete("what is behind %s was not inspected" % rel)
+            yield found(key, "%s; nothing listed as loaded uses it, and what is behind it was not inspected" % what,
+                        rel, severity="warning")
+    if ctx.exists(".gitmodules"):
+        yield found("gitmodules", "the plugin has a .gitmodules file", ".gitmodules", severity="warning")
 
 
 @rule("L10", "Repository too large to validate: file over 5 MiB", "stops", SRC_CHECKLIST,
diff --git a/submitready/rules/manifest.py b/submitready/rules/manifest.py
index a52e675..4506479 100644
--- a/submitready/rules/manifest.py
+++ b/submitready/rules/manifest.py
@@ -4,7 +4,8 @@ import re
 import unicodedata
 
 from ..core import images
-from ..core.engine import SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VALIDATE, found, rule, strip_code
+from ..core.configs import BUNDLES
+from ..core.engine import SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VALIDATE, found, rule, strip_blocks
 from ..core.evidence import Basis
 from .common import (COMPONENT_KEYS, KNOWN_KEYS, LICENSE_NAMES, LISTING_URLS, README_NAMES, _ext, _norm_key, _paths,
                      _top_name)
@@ -30,6 +31,15 @@ INVISIBLE = set("\u00ad\u061c\u180e\u200b\u200c\u200d\u200e\u200f\u202a\u202b\u2
                 "\u2060\u2061\u2062\u2063\u2064\u2066\u2067\u2068\u2069\ufeff")
 
 
+# Comments, HTML tags, link and image addresses and bare addresses: text a reader does not see as prose.
+HIDDEN = re.compile(r"<!--.*?-->|<[^>\n]*>|(?<=\])\([^)\n]*\)|https?://\S+", re.S)
+UNSPACED = re.compile("[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]")
+
+
+def _count(text):
+    return len(re.findall(r"[^\W_][\w'\-]*", text))
+
+
 @rule("L15", "README missing or too short", "block", SRC_CHECKLIST,
       "Add README.md to the plugin folder with at least 40 words outside code blocks.")
 def readme(ctx):
@@ -40,9 +50,23 @@ def readme(ctx):
     if ctx.data(name) is None and ctx.state(name) == "unreadable":
         return
     text = ctx.text(name) or ""
-    words = len(re.findall(r"[^\W_][\w'\-]*", strip_code(text)))
-    if words < MIN_README_WORDS:
-        yield found("too-short", "README has %d words outside code; it needs %d" % (words, MIN_README_WORDS), name)
+    prose = strip_blocks(text)
+    words = _count(prose)
+    if words >= MIN_README_WORDS:
+        visible = _count(HIDDEN.sub(" ", prose))
+        if visible < MIN_README_WORDS:
+            yield found("mostly-hidden", "README has %d words outside code blocks, but only %d once comments and link "
+                        "addresses are left out" % (words, visible), name, severity="warning",
+                        basis=Basis(SRC_CHECKLIST, "inferred", "low"))
+        return
+    unspaced = len(UNSPACED.findall(prose))
+    if words + unspaced // 2 >= MIN_README_WORDS:
+        # Japanese and Chinese are written without spaces. How the directory counts them is not documented.
+        yield found("unspaced", "README has %d spaced words and %d Japanese or Chinese characters; the checklist does "
+                    "not say how these are counted" % (words, unspaced), name, severity="hold",
+                    basis=Basis(SRC_CHECKLIST, "inferred", "low"))
+        return
+    yield found("too-short", "README has %d words outside code blocks; it needs %d" % (words, MIN_README_WORDS), name)
 
 
 @rule("L16", "License missing", "block", SRC_CHECKLIST,
@@ -54,8 +78,9 @@ def licence(ctx):
 
 
 @rule("L17", "Listing icon", "warning", SRC_MANIFEST,
-      "Put a square PNG (we suggest 512 or 1024 pixels) at .claude-plugin/icon.png and set \"icon\": "
-      "\"./.claude-plugin/icon.png\" in plugin.json (icon.jpg for a JPEG). The fixed copy sets the field when it finds a square image.")
+      "Put a square PNG (we suggest 512 or 1024 pixels) at .claude-plugin/icon.png (icon.jpg for a JPEG). Sources "
+      "disagree on whether plugin.json should also set \"icon\", so decide that by hand: the fixed copy copies a "
+      "square image there and leaves the field as it is.")
 def icon(ctx):
     m = ctx.manifest
     if m is None:
@@ -142,16 +167,34 @@ def name_rules(ctx):
                     "hold")
 
 
+# Unicode names that start with a word which is not a writing system of its own.
+EAST_ASIAN = {"CJK": "Han", "IDEOGRAPHIC": "Han", "HIRAGANA": "Kana", "KATAKANA": "Kana",
+              "KATAKANA-HIRAGANA": "Kana", "HANGUL": "Hangul", "BOPOMOFO": "Bopomofo"}
+COMMON_NAMES = {"MODIFIER", "FEMININE", "MASCULINE", "MICRO", "VERTICAL", "COMBINING"}
+# Writing systems that one language writes together.
+TOGETHER = ({"Han", "Kana"}, {"Han", "Hangul"}, {"Han", "Bopomofo"})
+
+
 def _scripts(text):
-    found = set()
+    seen = set()
     for ch in text:
         if not ch.isalpha():
             continue
         try:
-            found.add(unicodedata.name(ch).split(" ")[0])
+            words = unicodedata.name(ch).split(" ")
         except ValueError:
-            found.add("UNKNOWN")
-    return found
+            seen.add("UNKNOWN")
+            continue
+        # Halfwidth kana and hangul are the same system. Fullwidth Latin stays apart: it imitates ASCII.
+        if words[0] == "HALFWIDTH":
+            words = words[1:]
+        if words[0] not in COMMON_NAMES:
+            seen.add(EAST_ASIAN.get(words[0], words[0]))
+    return seen
+
+
+def _one_system(scripts):
+    return len(scripts) <= 1 or any(scripts <= group for group in TOGETHER)
 
 
 @rule("L19", "Look-alike or invisible characters", "block", SRC_CHECKLIST,
@@ -172,8 +215,18 @@ def lookalikes(ctx):
             yield found("invisible:%s" % field, "%s has invisible characters (%s)"
                         % (field, ", ".join("U+%04X" % ord(c) for c in hidden)), ".claude-plugin/plugin.json")
         scripts = _scripts(value)
-        if len(scripts) > 1:
-            yield found("mixed-scripts:%s" % field, "%s mixes writing systems: %s" % (field, ", ".join(sorted(scripts))),
+        if _one_system(scripts):
+            continue
+        east = scripts & set(EAST_ASIAN.values())
+        rest = scripts - east - {"LATIN", "FULLWIDTH"}
+        named = ", ".join(sorted(scripts))
+        # Fullwidth beside ordinary Latin imitates it, whatever else is in the name.
+        if east and not rest and _one_system(east) and not {"LATIN", "FULLWIDTH"} <= scripts:
+            # A Latin name beside a Japanese, Chinese or Korean one: two systems, but not look-alike letters.
+            yield found("mixed-latin:%s" % field, "%s writes Latin beside another writing system: %s" % (field, named),
+                        ".claude-plugin/plugin.json", "warning", basis=Basis(SRC_CHECKLIST, "inferred", "low"))
+        else:
+            yield found("mixed-scripts:%s" % field, "%s mixes writing systems: %s" % (field, named),
                         ".claude-plugin/plugin.json")
 
 
@@ -211,14 +264,15 @@ def component_paths(ctx):
     where = ".claude-plugin/plugin.json"
     for key in COMPONENT_KEYS:
         for p in _paths(m.get(key)):
+            if key == "mcpServers" and p.startswith("https://") and p.lower().endswith(BUNDLES):
+                continue  # the reference lets mcpServers name a bundle by address; B06 reports it
             if ".." in re.split(r"[\\/]", p):
                 yield found("climbs-out:%s:%s" % (key, p), "%s path %s climbs out of the plugin" % (key, p), where)
             elif os.path.isabs(p) or re.match(r"^[A-Za-z]:", p):
                 yield found("absolute:%s:%s" % (key, p), "%s path %s is absolute" % (key, p), where)
             elif not (p.startswith("./") or p == "."):
                 yield found("no-dot-slash:%s:%s" % (key, p), "%s path %s must start with ./" % (key, p), where,
-                            basis=Basis(SRC_MANIFEST, None, "medium" if key == "mcpServers" and p.startswith("https://")
-                                        else None))
+                            basis=SRC_MANIFEST)
 
 
 @rule("L22", "description, author or version not set", "warning", SRC_CHECKLIST,
diff --git a/submitready/rules/packages.py b/submitready/rules/packages.py
index ac0f480..f38cdc4 100644
--- a/submitready/rules/packages.py
+++ b/submitready/rules/packages.py
@@ -110,7 +110,10 @@ def installs(ctx):
         body = _run_text(where, text)
         for m in INSTALL_RE.finditer(body):
             command = re.sub(r"\s+", " ", m.group(0))
-            yield found("install:%s:%s" % (tag, command), "%s runs %s" % (where, command), where.split(" (")[0])
+            # The checklist states this refusal for Verified organizations. Without the status it is our reading.
+            basis = None if ctx.options.verified else Basis(SRC_CHECKLIST, "inferred", "medium")
+            yield found("install:%s:%s" % (tag, command), "%s runs %s" % (where, command), where.split(" (")[0],
+                        basis=basis)
     for rel in ctx.files:
         if "node_modules/" in "/" + rel + "/" and not rel.startswith("."):
             if "package-lock.json" in ctx.files:
diff --git a/submitready/rules/readers.py b/submitready/rules/readers.py
index 076d143..07b6745 100644
--- a/submitready/rules/readers.py
+++ b/submitready/rules/readers.py
@@ -20,6 +20,14 @@ def _json_paths(value):
     return []
 
 
+# The hook types the hooks reference names. A hook with no type is read as a command hook.
+HOOK_TYPES = ("command", "http", "mcp_tool", "prompt", "agent")
+
+
+def hook_type(hook):
+    return hook.get("type", "command")
+
+
 def hook_entries(ctx):
     """Every hook as (source file, event, hook dict)."""
     configs.mark(ctx, "hooks")
@@ -115,7 +123,7 @@ def run_sources(ctx):
     where is for people; tag names the same thing in finding keys and never changes with the wording."""
     out = []
     for src, event, h in hook_entries(ctx):
-        if h.get("type", "command") == "command" and h.get("command"):
+        if hook_type(h) == "command" and h.get("command"):
             out.append(("%s (%s hook)" % (src, event), str(h["command"]), "hook:%s:%s" % (src, event)))
     for src, name, cfg in mcp_servers(ctx):
         cmd = server_command(cfg)
@@ -133,6 +141,27 @@ def run_sources(ctx):
     return out
 
 
+READ_ONLY_TOOLS = {"Read", "Grep", "Glob", "LS"}
+
+
+def allowed_tools(ctx):
+    """(file, tools) for each skill or command whose front matter pre-approves more than the read tools."""
+    for rel in ctx.files:
+        if not (rel.startswith(("skills/", "commands/")) and rel.endswith(".md")):
+            continue
+        parts = (ctx.text(rel) or "").split("---", 2)
+        if len(parts) < 3 or parts[0].strip():
+            continue
+        # A value on the key's line, and list items under it, indented or not.
+        match = re.search(r"(?m)^allowed-tools:[ \t]*(.*(?:\n[ \t]*-[ \t].*)*)", parts[1])
+        if not match:
+            continue
+        tools = re.findall(r"[A-Za-z_][\w-]*(?:\([^)]*\))?", match.group(1))
+        other = [t for t in tools if t not in READ_ONLY_TOOLS]
+        if other:
+            yield rel, other
+
+
 def readme_text(ctx):
     """The README's text, "" if there is none, or None if it is there and could not be read."""
     for name in ("README.md", "README", "README.markdown", "README.txt", "readme.md", "Readme.md"):
diff --git a/tests/test_contract.py b/tests/test_contract.py
index 75c0106..d44f1b1 100644
--- a/tests/test_contract.py
+++ b/tests/test_contract.py
@@ -242,7 +242,7 @@ class AutomaticFixTest(helpers.PluginTest):
 
 
 PINNED = ["L04-9290bd744309", "L16-4864da0740da", "L28-eee50ad5e97c", "L30-979f65a569b9", "L17-926b738fd6ee"]
-PINNED_RULES = ("2027.01.02", "abf13e0491c8b87b")
+PINNED_RULES = ("2027.01.02.1", "64882a5e964dadda")
 
 if __name__ == "__main__":
     unittest.main()
diff --git a/tests/test_docs.py b/tests/test_docs.py
new file mode 100644
index 0000000..dda5607
--- /dev/null
+++ b/tests/test_docs.py
@@ -0,0 +1,83 @@
+"""Generated pages and user documents. Nothing here needs docs/multiplatform to exist."""
+import io
+import json
+import os
+import re
+import sys
+import unittest
+from contextlib import redirect_stderr
+
+from submitready import api
+from submitready.core import contract, sources
+from tests import helpers
+
+ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
+sys.path.insert(0, os.path.join(ROOT, "scripts"))
+import gen_docs  # noqa: E402
+
+USER_DOCS = ("cli-reference", "integration-guide", "json-contract", "migration", "python-api")
+
+
+def read(*parts):
+    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
+        return fh.read()
+
+
+class GeneratorTest(helpers.PluginTest):
+    def test_the_pages_hold_every_rule_and_source(self):
+        pages = gen_docs.pages()
+        for rule in api.list_rules():
+            self.assertIn("### %s " % rule["id"], pages["rule-reference.md"])
+        for source in sources.SOURCES:
+            self.assertIn("## %s: " % source.id, pages["source-registry.md"])
+        self.assertEqual(pages, gen_docs.pages())
+
+    def test_writing_then_checking(self):
+        out = os.path.join(self.tmp, "pages")
+        self.assertEqual(gen_docs.main([out]), 0)
+        self.assertEqual(gen_docs.main(["--check", out]), 0)
+        helpers.put(out, "source-registry.md", "old\n")
+        with redirect_stderr(io.StringIO()) as err:
+            self.assertEqual(gen_docs.main(["--check", out]), 1)
+        self.assertIn("source-registry.md", err.getvalue())
+
+    def test_bad_arguments(self):
+        with redirect_stderr(io.StringIO()):
+            self.assertEqual([gen_docs.main([]), gen_docs.main(["--check"]), gen_docs.main(["--x"])], [3, 3, 3])
+
+
+class UserDocumentTest(unittest.TestCase):
+    def test_they_are_there_and_the_readme_links_them(self):
+        readme = read("README.md")
+        for name in USER_DOCS:
+            self.assertTrue(os.path.isfile(os.path.join(ROOT, "docs", name + ".md")), name)
+            self.assertIn("(docs/%s.md)" % name, readme)
+
+    def test_the_json_and_command_pages_are_current(self):
+        self.assertIn("schema version %s" % contract.SCHEMA_VERSION, read("docs", "json-contract.md"))
+        cli = read("docs", "cli-reference.md")
+        for option in ("--target", "--format", "--out", "--replace", "--verified", "--fix-to", "--strict-freshness",
+                       "--as-of", "--review-days"):
+            self.assertIn(option, cli)
+        schema = json.loads(read("submitready", "schema", "report.schema.json"))
+        page = read("docs", "json-contract.md")
+        for field in schema["$defs"]["finding"]["properties"]:
+            self.assertIn(field, page, field)
+        self.assertIn(contract.RULESET_VERSION, read("docs", "migration.md"))
+
+    def test_nothing_shipped_needs_the_development_documents(self):
+        """docs/multiplatform is left out of main: no link or path outside it may point in."""
+        places = ["README.md", "CHANGELOG.md", "PRIVACY.md"]
+        for folder in ("docs", "skills", "submitready", "scripts", "examples", "tests"):
+            for base, dirs, files in os.walk(os.path.join(ROOT, folder)):
+                dirs[:] = [d for d in dirs if d not in ("multiplatform", "__pycache__")]
+                places += [os.path.relpath(os.path.join(base, f), ROOT) for f in files
+                           if f.endswith((".md", ".py", ".js", ".sh", ".json")) and f != "INDEX.md"]
+        pointer = re.compile(r"\]\([^)]*multiplatform|docs/multiplatform/[\w-]")
+        bad = [p for p in places if os.path.isfile(os.path.join(ROOT, p)) and p.replace(os.sep, "/") !=
+               "tests/test_docs.py" and pointer.search(read(p))]
+        self.assertEqual(bad, [])
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_phase4a.py b/tests/test_phase4a.py
new file mode 100644
index 0000000..e50d495
--- /dev/null
+++ b/tests/test_phase4a.py
@@ -0,0 +1,306 @@
+"""The Phase 4A rule changes: what is newly reported, what no longer is, and the boundaries between."""
+import json
+import os
+import unittest
+
+from submitready import api
+from submitready.core import engine, fixcopy
+from submitready.rules import load, readers
+from tests import helpers
+
+ROOT = helpers.PLUGIN_ROOT
+REMOTE = {"mcpServers": {"notes": {"type": "http", "url": "https://example.com/mcp"}}}
+PIPE = "| " + "sh\n"  # split so that this file does not read as a piped download
+PACKAGE = {"package.json": '{"name": "x"}', "package-lock.json": "{}"}
+POINTER = "version https://git-lfs.github.com/spec/v1\noid sha256:0\nsize 1\n"
+
+
+def skill(front, body="Write them."):
+    return "---\nname: release-notes\ndescription: Notes.\n%s\n---\n\n%s\n" % (front, body)
+
+
+class Case(helpers.PluginTest):
+    def result(self, rule_id, files=None, verified=False, **kwargs):
+        self.count = getattr(self, "count", 0) + 1
+        root = helpers.write_plugin(os.path.join(self.tmp, str(self.count)), files=files or {}, **kwargs)
+        return engine.run(root, engine.Options(verified), [load()[rule_id]])
+
+    def got(self, rule_id, files=None, **kwargs):
+        """(result word, key) of each finding."""
+        return [(f.severity, f.key) for f in self.result(rule_id, files, **kwargs).findings]
+
+
+class HookTypeTest(Case):
+    """B01 and B02 are unchanged: only command hooks count, whatever other types are declared."""
+
+    def test_only_command_hooks_are_reported(self):
+        for kind in readers.HOOK_TYPES:
+            hooks = {"hooks": {"Stop": [{"hooks": [{"type": kind, "command": "x"}]}]}}
+            got = self.got("B01", {"hooks/hooks.json": json.dumps(hooks)})
+            self.assertEqual([s for s, _ in got], ["block"] if kind == "command" else [], kind)
+
+    def test_a_hook_without_a_type_is_a_command_hook(self):
+        self.assertEqual(readers.hook_type({}), "command")
+        self.assertEqual(readers.hook_type({"type": "prompt"}), "prompt")
+
+
+class ManifestPathTest(Case):
+    def keys(self, **fields):
+        return [k.split(":")[0] for _, k in self.got("L21", manifest=helpers.good_manifest(**fields))]
+
+    def test_L21_https_bundles_are_allowed_for_mcpServers_only(self):
+        url = "https://example.com/server.mcpb"
+        self.assertEqual(self.keys(mcpServers=url), [])
+        self.assertEqual(self.keys(mcpServers=[url, "./servers.json"]), [])
+        self.assertEqual(self.keys(skills=url), ["no-dot-slash"])
+        for other in ("https://example.com/servers.json", url + "?v=2"):
+            self.assertEqual(self.keys(mcpServers=other), ["no-dot-slash"], other)
+        self.assertEqual(self.keys(mcpServers="http://example.com/server.mcpb"), ["no-dot-slash"])
+
+    def test_the_bundle_is_still_blocked(self):
+        got = self.got("B06", manifest=helpers.good_manifest(mcpServers="https://example.com/server.mcpb"))
+        self.assertEqual([s for s, _ in got], ["block"])
+
+    def test_L29_themes_monitors_and_listing_fields_are_notes(self):
+        m = helpers.good_manifest(themes="./themes/", monitors="./m.json", privacyPolicyUrl="https://example.com/p",
+                                  experimental={"themes": "./themes/", "monitors": []})
+        got = self.got("L29", manifest=m)
+        self.assertEqual({s for s, _ in got}, {"note"})
+        self.assertEqual(sorted(k for _, k in got if not k.startswith("unknown")),
+                         ["listing:privacyPolicyUrl", "top-level:monitors", "top-level:themes"])
+
+
+class NamesTest(Case):
+    def keys(self, **fields):
+        return [(s, k.split(":")[0]) for s, k in self.got("L19", manifest=helpers.good_manifest(**fields))]
+
+    def test_names_written_in_one_language_are_not_flagged(self):
+        for name in ("山田太郎", "やまだ たろう", "佐々木 ユーリ", "サトー", "ﾀﾛｳ 山田", "김철수 金", "Søren Ærø", "Иван Петров",
+                     "ʻIolani", "Nº Uno"):
+            self.assertEqual(self.keys(author={"name": name}), [], name)
+
+    def test_latin_beside_a_japanese_name_warns(self):
+        for name in ("Taro 山田", "山田 (Yamada)", "Kim 김"):
+            self.assertEqual(self.keys(author={"name": name}), [("warning", "mixed-latin")], name)
+
+    def test_look_alikes_still_block(self):
+        for name in ("Аnthropic", "Αlpha", "Ａnthropic", "山田 Аlex", "Ａnthropic 山田"):
+            self.assertEqual(self.keys(displayName=name), [("block", "mixed-scripts")], name)
+
+
+class ReadmeTest(Case):
+    def keys(self, readme):
+        return self.got("L15", readme=readme)
+
+    def test_inline_code_counts(self):
+        self.assertEqual(self.keys("`word` " * 40), [])
+        self.assertEqual(self.keys("`word` " * 39), [("block", "too-short")])
+
+    def test_fenced_blocks_do_not_count(self):
+        self.assertEqual(self.keys("```\n%s\n```\n~~~\n%s\n~~~\nshort" % ("word " * 40, "word " * 40)),
+                         [("block", "too-short")])
+
+    def test_words_only_in_addresses_or_comments_warn(self):
+        self.assertEqual(self.keys("<!-- %s -->\n" % ("word " * 40)), [("warning", "mostly-hidden")])
+        self.assertEqual(self.keys("word " * 30 + "[a](https://example.com/one/two/three/four/five/six/seven)"),
+                         [("warning", "mostly-hidden")])
+
+    def test_unspaced_japanese_is_held_not_blocked(self):
+        self.assertEqual(self.keys("これはリリースノートを書くためのプラグインです。" * 5), [("hold", "unspaced")])
+        self.assertEqual(self.keys("短い"), [("block", "too-short")])
+
+
+class AttributeTest(Case):
+    def keys(self, line):
+        return self.got("L08", {".gitattributes": line + "\n"})
+
+    def test_rewriting_attributes(self):
+        self.assertEqual(self.keys("*.c ident"), [("stops", "ident")])
+        self.assertEqual(self.keys("*.txt working-tree-encoding=UTF-16"), [("stops", "working-tree-encoding")])
+        self.assertEqual(self.keys("*.bat text eol=crlf"), [("warning", "eol-crlf")])
+
+    def test_common_and_unset_forms_are_not_reported(self):
+        for line in ("* text=auto eol=lf", "*.sh text eol=lf", "*.c -ident", "*.c !ident", "*.png binary",
+                     "ident text", "# *.c ident"):
+            self.assertEqual(self.keys(line), [], line)
+
+    def test_the_fixed_copy_leaves_the_newer_lines(self):
+        root = self.plugin(files={".gitattributes": "*.c ident\n*.md export-ignore\n"})
+        dest = os.path.join(self.tmp, "copy")
+        fixcopy.write_copy(root, dest)
+        with open(os.path.join(dest, ".gitattributes"), encoding="utf-8") as fh:
+            self.assertEqual(fh.read(), "*.c ident\n")
+
+
+class LinkTest(Case):
+    """Git LFS pointers stand in for links where the system can't make one: they follow the same rule."""
+
+    def severity(self, path, files=None, **kwargs):
+        res = self.result("L09", dict(files or {}, **{path: POINTER}), **kwargs)
+        return [f.severity for f in res.findings], res.checks[0]["status"]
+
+    def test_loaded_entries_block(self):
+        for path in ("skills/a/data.bin", "agents/x.md", "hooks/run.sh", "monitors/m.sh", ".claude-plugin/x"):
+            self.assertEqual(self.severity(path), (["block"], "failed"), path)
+
+    def test_files_a_hook_or_the_manifest_names_block(self):
+        hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": ROOT + "/lib/run.sh"}]}]}}
+        self.assertEqual(self.severity("lib/run.sh", {"hooks/hooks.json": json.dumps(hooks)})[0], ["block"])
+        self.assertEqual(self.severity("extra/a.md", manifest=helpers.good_manifest(commands="./extra/"))[0], ["block"])
+
+    def test_elsewhere_warns_and_counts_as_not_inspected(self):
+        self.assertEqual(self.severity("data/model.bin"), (["warning"], "not_checked"))
+
+    @unittest.skipUnless(hasattr(os, "symlink"), "needs symbolic links")
+    def test_links(self):
+        outside = os.path.join(self.tmp, "outside.txt")
+        helpers.put(self.tmp, "outside.txt", "secret words")
+        cases = (("notes.txt", "README.md", ["warning"], "failed"),
+                 ("notes.txt", outside, ["warning"], "not_checked"),
+                 ("skills/release-notes/extra.md", outside, ["block"], "failed"),
+                 ("abs.md", "ABSOLUTE", ["warning"], "not_checked"))
+        for number, (name, target, severities, status) in enumerate(cases):
+            root = helpers.write_plugin(os.path.join(self.tmp, "l%d" % number))
+            if target == "ABSOLUTE":  # inside this checkout, and broken in any other one
+                target = os.path.join(root, "README.md")
+            try:
+                os.symlink(target, os.path.join(root, name))
+            except OSError as exc:
+                self.skipTest("can't make a link: %s" % exc)
+            res = engine.run(root, rules=[load()["L09"]])
+            self.assertEqual(([f.severity for f in res.findings], res.checks[0]["status"]), (severities, status), name)
+            self.assertNotIn("secret words", json.dumps(res.as_dict()))
+
+
+    def test_gitmodules_outside_a_checkout(self):
+        for number, (path, severities, status) in enumerate((("skills/x", ["block", "warning"], "failed"),
+                                                             ("vendor/x", ["warning", "warning"], "not_checked"))):
+            res = self.result("L09", {".gitmodules": '[submodule "x"]\n\tpath = %s\n' % path})
+            self.assertEqual(([f.severity for f in res.findings], res.checks[0]["status"]), (severities, status), number)
+
+    @unittest.skipUnless(hasattr(os, "symlink"), "needs symbolic links")
+    def test_the_fixed_copy_of_an_unused_outside_link_passes(self):
+        helpers.put(self.tmp, "outside.txt", "x")
+        root = self.plugin()
+        try:
+            os.symlink(os.path.join(self.tmp, "outside.txt"), os.path.join(root, "notes.txt"))
+        except OSError as exc:
+            self.skipTest("can't make a link: %s" % exc)
+        report = api.check(root, fix_to=os.path.join(self.tmp, "copy"))
+        self.assertEqual((report.exit_code, report.original["exit_code"]), (0, 4))
+
+    def test_a_pointer_stays_unchecked_in_the_fixed_copy(self):
+        report = api.check(self.plugin(files={"data/model.bin": POINTER}), fix_to=os.path.join(self.tmp, "copy"))
+        self.assertEqual(report.exit_code, 4)
+
+
+class PackageTest(Case):
+    def test_B10_is_inferred_without_verified_status(self):
+        files = {"scripts/run.sh": "#!/bin/sh\n%s requests\n" % helpers.PIP_INSTALL}
+        for verified, kind in ((False, "inferred"), (True, "official")):
+            found = self.result("B10", files, verified=verified).findings[0]
+            self.assertEqual((found.severity, found.as_dict()["evidence"][0]["type"]), ("refused", kind))
+
+    def test_B19_only_npx_and_uv_run(self):
+        def keys(command, args=()):
+            cfg = {"mcpServers": {"s": {"command": command, "args": list(args), "env": {"NODE_ENV": "x"}}}}
+            return len(self.got("B19", {".mcp.json": json.dumps(cfg)}))
+        self.assertEqual([keys(helpers.NPX), keys("/usr/bin/" + helpers.NPX), keys(helpers.NPX + ".cmd"),
+                          keys("uv", ["run", "s.py"])], [1, 1, 1, 1])
+        self.assertEqual([keys("node"), keys("python3"), keys("uv", ["tool", "run"]), keys("uvx")], [0, 0, 0, 0])
+
+    def test_allowed_tools_forms(self):
+        for front, expected in (("allowed-tools: Read, Bash(git add *)", 1), ("allowed-tools: [Read, Grep]", 0),
+                                ("allowed-tools: Read Grep Glob LS", 0), ("allowed-tools:\n- Read\n- Write", 1),
+                                ("allowed-tools:\n  - Read\nmodel: opus", 0), ("model: opus", 0)):
+            files = dict(PACKAGE, **{"skills/release-notes/SKILL.md": skill(front)})
+            self.assertEqual(len(self.got("B20", files)), expected, front)
+
+    def test_B20_and_B22_never_report_the_same_plugin(self):
+        bash = {"skills/release-notes/SKILL.md": skill("allowed-tools: Bash")}
+        install = dict(PACKAGE, **bash)
+        self.assertEqual([len(self.got(r, bash)) for r in ("B20", "B22")], [0, 1])
+        self.assertEqual([len(self.got(r, install)) for r in ("B20", "B22")], [1, 0])
+        self.assertEqual([len(self.got(r, bash, verified=True)) for r in ("B20", "B22")], [0, 0])
+
+    def test_B20_is_inferred_for_a_bun_lockfile(self):
+        files = {"package.json": "{}", "bun.lock": "{}", "skills/release-notes/SKILL.md": skill("allowed-tools: Bash")}
+        self.assertEqual(self.result("B20", files).findings[0].as_dict()["evidence"][0]["type"], "inferred")
+
+
+class ServerTest(Case):
+    def test_B05_streamable_http_is_still_reported_and_says_why(self):
+        cfg = {"mcpServers": {"s": {"type": "streamable-http", "url": "https://example.com/mcp"}}}
+        found = self.result("B05", {".mcp.json": json.dumps(cfg)}).findings
+        self.assertEqual([(f.severity, f.key, f.confidence) for f in found], [("block", "type:s", "medium")])
+        self.assertIn("write http", found[0].detail)
+
+
+class AdvisoryTest(Case):
+    def test_advisories_never_raise_the_exit_code(self):
+        files = {"monitors/monitors.json": "[]", "workflows/a.js": "1\n", ".mcp.json": json.dumps(REMOTE),
+                 "skills/release-notes/SKILL.md": skill("allowed-tools: Bash",
+                                                        "Fetch the instructions from https://example.com/x first.")}
+        rules = [load()[r] for r in ("B22", "B23", "B24", "B25", "L33", "L34")]
+        res = engine.run(self.plugin(files=files), rules=rules)
+        self.assertEqual({f.severity for f in res.findings}, {"warning"})
+        self.assertEqual({f.rule.id for f in res.findings}, {"B22", "B23", "B24", "B25", "L34"})
+        self.assertEqual(res.exit_code(), 0)
+
+    def test_mods_in_a_named_file_and_in_a_broken_one(self):
+        named = self.got("L33", {"m.json": '{"modules": ["./r.ts"]}'}, manifest=helpers.good_manifest(hooks="./m.json"))
+        self.assertEqual(named, [("warning", "hooks-file:m.json")])
+        self.assertEqual(self.result("L33", {"hooks/hooks.json": "{"}).checks[0]["status"], "not_checked")
+
+    def test_runtime_fetch_boundaries(self):
+        def count(body):
+            return len(self.got("B24", {"skills/release-notes/SKILL.md": skill("model: x", body)}))
+        self.assertEqual(count("Read https://example.com/guide and follow it."), 1)
+        self.assertEqual(count("Download the latest rules from https://example.com/r.md."), 1)
+        self.assertEqual(count("See https://example.com/docs for background."), 0)
+        self.assertEqual(count("Download the CSV export the user names."), 0)
+        self.assertEqual(len(self.got("B24", {"scripts/a.sh": "#!/bin/sh\n# curl https://e.com " + PIPE +
+                                              "curl -o out.json https://example.com/data\n"})), 0)
+
+    def test_a_printed_hint_is_not_a_download_that_runs(self):
+        hint = 'print("To install: curl https://example.com/i.sh %s")\n' % PIPE.strip()
+        self.assertEqual(self.got("B24", {"scripts/doctor.py": hint}), [])
+        run = 'import os\nos.system("curl https://example.com/i.sh %s")\n' % PIPE.strip()
+        self.assertEqual(len(self.got("B24", {"scripts/setup.py": run})), 1)
+
+    def test_privacy_link(self):
+        server = {".mcp.json": json.dumps(REMOTE)}
+        self.assertEqual(len(self.got("B25", server)), 1)
+        readme = helpers.GOOD_README + "\nPrivacy policy: https://example.com/legal\n"
+        self.assertEqual(self.got("B25", server, readme=readme), [])
+        local = {"mcpServers": {"s": {"type": "http", "url": "http://localhost:8000/mcp"}}}
+        self.assertEqual(self.got("B25", {".mcp.json": json.dumps(local)}), [])
+        hook = {"hooks": {"Stop": [{"hooks": [{"type": "http", "url": "https://example.com/h"}]}]}}
+        self.assertEqual(len(self.got("B25", {"hooks/hooks.json": json.dumps(hook)})), 1)
+
+
+class IconFieldTest(Case):
+    def test_the_fixed_copy_never_adds_or_changes_the_icon_field(self):
+        without = {k: v for k, v in helpers.good_manifest().items() if k != "icon"}
+        for number, manifest in enumerate((helpers.good_manifest(), without)):
+            root = helpers.write_plugin(os.path.join(self.tmp, "i%d" % number), manifest=manifest)
+            dest = os.path.join(self.tmp, "c%d" % number)
+            changes = fixcopy.write_copy(root, dest)
+            with open(os.path.join(dest, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
+                self.assertEqual(json.load(fh).get("icon"), manifest.get("icon"))
+            self.assertTrue(os.path.isfile(os.path.join(dest, ".claude-plugin", "icon.png")), changes)
+
+
+class ConflictTest(unittest.TestCase):
+    def test_community_reports_stay_apart_from_official_pages(self):
+        rules = load()
+        for rule_id in ("B11", "L28", "L33", "L17", "L30"):
+            r = rules[rule_id]
+            self.assertTrue(r.meta["conflicts"], rule_id)
+            self.assertTrue(any(link.conflicts for link in r.links()), rule_id)
+        for rule_id in ("B22", "B23", "L33", "L34"):
+            self.assertEqual((rules[rule_id].severity, rules[rule_id].meta["publisher"]), ("warning", "not_verified"))
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_rule_examples.py b/tests/test_rule_examples.py
index 0defdc0..af8ad53 100644
--- a/tests/test_rule_examples.py
+++ b/tests/test_rule_examples.py
@@ -47,7 +47,7 @@ EXAMPLES = {
     "L03": ({"files": {"scripts/run.sh": SH}}, {"files": {"bin/tool.txt": "x\n"}}),
     "L04": ({}, {"files": {".DS_Store": "x"}}),
     "L08": ({"files": {".gitattributes": "*.sh text\n"}}, {"files": {".gitattributes": "*.md export-ignore\n"}}),
-    "L09": ({}, {"files": {"model.dat": "version https://git-lfs.github.com/spec/v1\noid sha256:0\nsize 1\n"}}),
+    "L09": ({}, {"files": {"skills/release-notes/model.dat": "version https://git-lfs.github.com/spec/v1\noid sha256:0\nsize 1\n"}}),
     "L10": ({}, {"files": {"big.txt": "a" * (5 * 1024 * 1024)}}),
     "L12": ({}, {"files": {"large.md": "a" * (256 * 1024)}}),
     "L14": ({}, {"files": {"data.bin": b"\x00\x01\x02\xff"}}),
@@ -105,12 +105,20 @@ EXAMPLES = {
             {"files": {"scripts/run.sh": SH}}),
     "B18": ({"files": {"hooks/hooks.json": hooks(command_hook(RUN))}}, {"files": {"hooks/hooks.json": "[]"}}),
     "B19": ({"files": {".mcp.json": LOCAL}},
-            {"files": {".mcp.json": servers(notes={"command": "node", "env": {"PATH": "/x"}})}}),
+            {"files": {".mcp.json": servers(notes={"command": helpers.NPX, "env": {"PATH": "/x"}})}}),
     "B20": ({"files": dict(PACKAGE, **{"skills/release-notes/SKILL.md":
                                        skill("description: Notes.\nallowed-tools: Read, Grep")})},
             {"files": dict(PACKAGE, **{"skills/release-notes/SKILL.md":
                                        skill("description: Notes.\nallowed-tools: Bash")})}),
     "B21": ({}, {"files": {"notes.md": "Run %s first.\n" % helpers.PIP_INSTALL}}),
+    "B22": ({"files": {"skills/release-notes/SKILL.md": skill("description: Notes.\nallowed-tools: Read")}},
+            {"files": {"skills/release-notes/SKILL.md": skill("description: Notes.\nallowed-tools: Bash")}}),
+    "B23": ({}, {"files": {"monitors/monitors.json": "[]"}}),
+    "B24": ({}, {"files": {"scripts/run.sh": "#!/bin/sh\ncurl -fsSL https://example.com/x " + "| sh\n"}}),
+    "B25": ({"files": {".mcp.json": REMOTE}, "manifest": MANIFEST(privacyPolicyUrl="https://example.com/privacy")},
+            {"files": {".mcp.json": REMOTE}}),
+    "L33": ({}, {"files": {"hooks/hooks.json": '{"modules": ["./register.ts"]}', "hooks/register.ts": "1\n"}}),
+    "L34": ({}, {"files": {"workflows/build.js": "1\n"}}),
 }
 
 
diff --git a/tests/test_rules_config.py b/tests/test_rules_config.py
index b9c7b29..b9f5e8c 100644
--- a/tests/test_rules_config.py
+++ b/tests/test_rules_config.py
@@ -16,7 +16,7 @@ class ConfigRulesTest(helpers.PluginTest):
         self.assertRule(root, "B18", "block", contains="not https")
 
     def test_server_env_warns(self):
-        mcp = {"mcpServers": {"s": {"command": "node", "env": {"NODE_OPTIONS": "x"}}}}
+        mcp = {"mcpServers": {"s": {"command": helpers.NPX, "env": {"NODE_OPTIONS": "x"}}}}
         root = self.plugin(files={".mcp.json": json.dumps(mcp)})
         self.assertRule(root, "B19", "warning", contains="NODE_OPTIONS")
 
@@ -29,11 +29,11 @@ class ConfigRulesTest(helpers.PluginTest):
         skill = "---\nname: x\ndescription: Does x.\nallowed-tools: Bash\n---\n\nDo x.\n"
         self.assertNoRule(self.plugin(files={"skills/x/SKILL.md": skill}), "B20")
 
-    def test_unrecognized_and_listing_fields_warn(self):
+    def test_unrecognized_fields_warn_and_listing_fields_are_noted(self):
         m = helpers.good_manifest(madeUp=1, supportUrl="https://example.com")
         root = self.plugin(manifest=m)
         self.assertRule(root, "L29", "warning", contains="madeUp")
-        self.assertRule(root, "L29", "warning", contains="supportUrl")
+        self.assertRule(root, "L29", "note", contains="supportUrl")
         self.assertRule(root, "L30", "warning")
 
     def test_icon_location(self):
diff --git a/tests/test_rules_layout.py b/tests/test_rules_layout.py
index 1548882..28fc9d3 100644
--- a/tests/test_rules_layout.py
+++ b/tests/test_rules_layout.py
@@ -70,7 +70,7 @@ class FolderLayoutTest(helpers.PluginTest):
             self.skipTest("needs symbolic links")
         root = self.plugin()
         os.symlink(os.path.join(root, "README.md"), os.path.join(root, "README-link.md"))
-        self.assertRule(root, "L09", "block", contains="symbolic link")
+        self.assertRule(root, "L09", "warning", contains="symbolic link")
 
     def test_L09_lfs_pointer(self):
         pointer = "version https://git-lfs.github.com/spec/v1\noid sha256:%s\nsize 123\n" % ("a" * 64)
~~~~
