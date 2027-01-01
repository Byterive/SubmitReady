# Phase 2 review

For an independent reviewer without access to the development machine. SubmitReady checks a Claude plugin folder against the plugin directory's submission rules. Phase 2 made it an installable package with a command, a Python API and a versioned JSON report. Nothing was pushed, published or submitted.

What to judge: the requirement trace and the eight choices in the implementation report, the two exit-code changes under backward compatibility, and what remains untested. The full code diff is at the end.


## Phase 2 implementation report

Date: 2027-01-02. Branch `feature/multi-platform-validation`, not pushed. SubmitReady 0.1.0, rule set 2027.01.01, JSON schema 1.0.

### Result

SubmitReady is now an installable package with one engine behind four ways in: the `submitready` command, the Python API, a single-file build and the unchanged `scripts/preflight.py` that the Claude plugin uses. Claude is still the only target.

### Before Phase 2

| step | result |
|-|-|
| Merge PR #12 | Checks were green on 4e86923. Merged into main as ae771b8; the run on main passed. |
| Bring main into the branch | 6afd5a5. Conflicts in CHANGELOG.md and README.md only, as the Phase 1 report said. |
| Golden changes | Only B21 findings (hooks: 2, verified: 1), the warning counts, and the saved rule count 50 to 53 in the JSON copies. |
| Regression suite | 204 tests as expected; 4 skipped on Windows, 3 on Linux. No difference to explain. |
| Probe plugins | Three made, in VALIDATE-DUMMIES.md (in this file). Not run in the portal: that is yours to do. Nothing published. |

### Layout

    submitready/__init__.py   version; the API names, loaded on first use
    submitready/__main__.py   python -m submitready
    submitready/api.py        check, list_rules, versions, report_schema
    submitready/cli.py        "submitready" and the preflight.py options
    submitready/core/         engine, context, layout, configs, redact, report,
                              contract (new), fixcopy, safe_write, images
    submitready/rules/        layout, behaviour, restricted, config, inputs
    submitready/schema/       report.schema.json
    scripts/preflight.py      17-line wrapper, no install needed
    scripts/build_pyz.py      single-file build
    examples/                 Python, Node.js, shell, and a fix-and-recheck loop
    pyproject.toml            pip and pipx; no runtime dependency

The move was one commit (4d1e496) with no behaviour change: the golden reports stayed byte for byte the same.

### Commits

| commit | what |
|-|-|
| 6afd5a5 | merge main (PR #12) |
| 1b9a5dc | probe plugin instructions |
| 4d1e496 | move into the package |
| 5fd9e61 | B14, other wrong-typed fields, unreadable parent .gitattributes |
| 50c1223 | JSON contract, schema, ids |
| cb53f7b | API, command, single-file build |
| f0a5820 | examples; README names the new files |
| 3363ab2 | mask package name and notes; lone surrogates in ids |
| 62bff88, 0652af8 | these documents |
| 46b2cf4 | house findings labelled as SubmitReady's own; shipped schema accepts later 1.x; lone surrogates printed, not fatal |
| after it | documents updated |

cb53f7b was committed with one failing test (the self-check wanted the new script named in the README); f0a5820 fixes it. Every other code commit passed.

46b2cf4 fixes three defects found in review before handover: findings that are SubmitReady's own opinion (B17 script list, three L17 messages, a crashed rule) carried an official documentation link; the schema would have rejected a 1.1 report; and half a surrogate pair in a manifest URL ended Markdown, text and `--out` with exit 3.

### Requirement trace

| requirement | status | evidence |
|-|-|-|
| pip and pipx install | done on Windows; pipx untested on Linux | TEST-RESULTS.md (in this file) |
| Portable execution | done | build_pyz.py; test_the_single_file_build_runs_and_keeps_exit_codes |
| Python API | done | api.py; ApiTest |
| Any working directory | done, with one limit for `python -m` | OtherFolderTest; CLI-REFERENCE.md (in this file) |
| Versioned JSON, schema, contract tests | done | tests/test_contract.py; cross-checked with jsonschema |
| Stable finding ids | done | FindingIdTest: two folders, inside Git, pinned values on Windows and Linux |
| Verdict apart from eligibility | done | `technical_verdict`, `eligibility` |
| Stable exit codes | done, two changes | BACKWARD-COMPATIBILITY.md (in this file) |
| Fix instructions for people and machines | done | `fix`, `remediation` |
| Non-interactive | done | tests run with stdin closed |
| Standard library, Python 3.11+ | done | pyproject has no dependencies; tested 3.11, 3.13, 3.14 |
| check, rules list, version | done | CommandTest |
| No unimplemented platform claimed | done | other targets exit 3 |
| preflight.py kept, no install needed | done | clean copy with `python -I`, and one live headless run of the skill |
| B14 malformed headers | done | tests/test_malformed_fields.py |
| Unreadable parent .gitattributes | done | ParentGitattributesTest |
| Both verdicts with --fix-to | done | test_fix_to_reports_both_verdicts |
| Eligibility unknown without evidence | done | always unknown; `--verified` is recorded as the caller's claim |
| Python, Node.js, shell examples | done; Node not run on Linux | examples/, tests/test_examples.py |
| External project loop | done | examples/fix_loop.py |
| Install, upgrade, uninstall, reinstall | done | TEST-RESULTS.md (in this file) |
| Documents and REVIEW.md | done | this folder |
| No push, PyPI, listing or Phase 3 | held | |

### Choices I made that you may want to change

1. A finding id is the rule id plus 12 hex digits of SHA-256 over the rule, the path inside the plugin and either the rule's own key or the redacted detail with free-standing numbers blanked.
2. `technical_verdict` is one of passed, held, blocked, incomplete, not_run, and follows the exit code.
3. `severity` repeats `result`. The affected file is `path` and the recommended fix is `fix`, as before.
4. The API names are `list_rules`, `versions` and `report_schema`, because `rules`, `schema` and `version` would collide with package names.
5. `remediation.automatic` is "yes" only for L04 and L31.
6. The eligibility line is printed by `submitready check`, not by preflight.py, so its reports stay as they were.
7. The version stays 0.1.0, matching plugin.json.
8. Server `headers`, `env` and `args` of the wrong type are now reported too. This goes a little past the B14 request: each was a silent pass.

### Files

`git diff -M 6afd5a5 46b2cf4` without docs/: 50 files, +2227 -257. The list is in the end of this file.

### Rollback

    git revert --no-edit 46b2cf4 3363ab2 f0a5820 cb53f7b 50c1223 5fd9e61 4d1e496

Rehearsed in a scratch clone: no conflicts, 204 tests pass. Of the documents, only VALIDATE-DUMMIES.md and what the later document commits added remain. To undo the merge of main as well: `git revert -m 1 6afd5a5`.

## Backward compatibility

### Unchanged

- `scripts/preflight.py` and its options; the skill's command line.
- Markdown and text reports of a single check: byte for byte, checked by the golden tests (apart from what B21 adds).
- Every existing JSON key and its type. Rule ids. Exit code meanings.
- No install is needed for the Claude plugin.

### Added

- `--target` on preflight.py.
- JSON keys at the top and in each finding (JSON-CONTRACT.md (in this file)).

### Changed

| change | effect |
|-|-|
| `--fix-to` reports show the original and the copy's verdicts on two lines | a script reading the one bold verdict line of the Markdown must look for "Fixed copy:" |
| JSON on standard output is written as UTF-8 bytes with LF line ends | before, Windows used the console code page and CRLF |
| HTTP hook `headers` of the wrong type: exit 4 to exit 1 | it was a crashed rule; it is now an L32 hold |
| Server `headers`, `env`, `args` of the wrong type, or a server that is not an object: can now exit 1 | before, the rules skipped them and could pass |
| An unreadable .gitattributes above the plugin: L08 is not_checked, not error | exit code stays 4 |
| Crash diagnostics name `core/x.py` or `rules/x.py` | |
| The modules in scripts/ moved into submitready/ | anything that imported them directly must change; nothing documented did |

## Remaining issues

### Waiting for you

- Run the three probe plugins through Validate before Phase 4 (VALIDATE-DUMMIES.md (in this file)). B01 and B02 are unchanged until then.

### Shipping

- The repository root is the plugin, so every committed file ships with it. Files other than images were 180 KiB on main, 514 KiB at the end of Phase 1 and 596 KiB before these documents and about 790 KiB with them; the directory's limit without Verified status is 500 KiB. I did not report this at the end of Phase 1. It matters only if this branch is merged and the full plugin submitted without Verified status, which its scripts already rule out. The documents under docs/multiplatform are the largest part.
- Nothing is on PyPI, and the name there is not checked. The single-file build is not signed.
- README.md has no install instructions for the package, to keep the text the policy check reads short. They are in CLI-REFERENCE.md (in this file).

### Behaviour

- `python -m submitready` is not safe from an untrusted folder; see the command line reference.
- The plugin folder's own path is printed as given, even if a folder name looks like a credential.
- A plugin folder that Git ignores, inside a repository, is reported as 0 files and "no plugin.json". It does not pass, but the message does not say why. This predates Phase 2.
- `--fix-to` exits 3 if it has to rewrite a plugin.json that holds half a surrogate pair. This predates Phase 2.
- Evidence type is set per rule, with overrides for the SubmitReady opinions found so far. A per-finding review is Phase 3.
- A server `command` that is not text is turned into text and not reported. LSP server fields are not type-checked.
- A finding id that has no rule key changes if the message is reworded. A Windows junction and a symbolic link give different ids.
- `line` is set by four rules only. `confidence` is always null. Several rules share one "last verified" date.
- `remediation` and evidence types live in tables beside the engine, not in each rule (Phase 3).

### Code

- submitready/rules/layout.py and behaviour.py are over the 400-line budget, as before the move.

### Not tested

macOS; Linux on 3.11 and 3.13; pipx on Linux; the Node.js example on Linux; CI for this branch.

## Phase 2 test results

Run on 2027-01-02 against commit 46b2cf4, the last code commit. The install lifecycle, clean-copy plugin, live skill and schema checks below were all repeated on it.

| environment | tests | result |
|-|-|-|
| Windows 11, Python 3.14.6 | 255 | OK, 5 skipped |
| Windows 11, Python 3.13.17 | 255 | OK, 5 skipped |
| Windows 11, Python 3.11.9 | 255 | OK, 5 skipped |
| Linux (WSL Ubuntu), Python 3.14.4 | 255 | OK, 4 skipped |

Command: `python -m unittest discover -s tests -t .`

Skipped on Windows: two case-sensitivity tests, the POSIX permission test, the POSIX Git script test and the shell example. Skipped on Linux: two junction tests, the planted git.exe test and the Node.js example.

### Counts

| point | tests |
|-|-|
| end of Phase 1 (c37c744) | 202 |
| after main was merged (6afd5a5) | 204 |
| after the field fixes (5fd9e61) | 216 |
| after the contract (50c1223) | 231 |
| before the review fixes (3363ab2) | 252 |
| end of Phase 2 (46b2cf4) | 255 |

### Existing tests that changed

- Imports follow the package move (most files).
- tests/helpers.py puts the repository root on the path.
- test_golden: saved findings are compared key by key, since findings gained keys. Saved values did not change.
- test_reliability, HTTP hook with text headers: expected a crashed rule (`error`); now `not_checked` with exit 1.
- test_safety: the network-import scan covers the whole package, not only scripts/.

### Self-check

`python -I scripts/preflight.py . --verified`: exit 0 on Windows and Linux. `claude plugin validate . --profile directory` (2.1.357) passed with warnings during the move.

Without `--verified` it exits 2 (L28): scripts, pyproject.toml, and more than 500 KiB of files. See REMAINING-ISSUES.md (in this file).

### Install lifecycle

Wheels built from `git archive` copies, installed into fresh environments, run from an unrelated folder holding planted json.py, argparse.py and submitready.py. After each install: version, check of a clean plugin (0), a faulty one (2), an unsupported target (3), rules list, and for pip the API and `python -I -m`.

| | install | upgrade to 0.1.1 | uninstall | reinstall |
|-|-|-|-|-|
| pip, Windows 3.14 | ok | ok | ok, no files left | ok |
| pip, Windows 3.11 | ok | ok | ok, no files left | ok |
| pip, Linux 3.14 | ok | ok | ok | ok |
| pipx 1.22.0, Windows 3.14 and 3.11 | ok | ok (`install --force`) | ok | ok |
| pipx, Linux | not tested: this system has no ensurepip | | | |

Linux pip was run through the pip wheel bundled with Windows Python, into an environment made with `--without-pip`. The 0.1.1 wheel was a throwaway copy with only the version changed.

### Other checks

- The report schema validated seven real outputs with the `jsonschema` library, including this repository's and both error shapes.
- The Claude plugin from a clean copy, no package installed: `python -I scripts/preflight.py` worked and wrote no cache files; `claude plugin validate` passed.
- One headless Claude Code run (haiku) with `--plugin-dir` on a faulty sample: the skill ran the script and reported the L04 verdict and exit code 2.

### Not tested

macOS; Linux on 3.11 and 3.13; GitHub CI for this branch (not pushed); the portal's Validate; the skill in Claude Desktop or Cowork; use of the API from several threads.

## Command line reference

### Install

Nothing is published to PyPI, and who owns the name there is not checked. Install from a copy of the repository or from a wheel built from it:

    python -m pip install ./SubmitReady
    pipx install ./SubmitReady

    python -m pip wheel --no-deps -w dist ./SubmitReady
    python -m pip install --no-index dist/submitready-0.1.0-py3-none-any.whl

Building downloads setuptools from PyPI. Running SubmitReady needs nothing but Python 3.11 or later and, for repository checks, Git.

Without installing:

    python scripts/preflight.py PLUGIN
    python scripts/build_pyz.py dist/submitready.pyz
    python submitready.pyz check PLUGIN

### Commands

    submitready check [PLUGIN] [--target claude] [--format md|text|json]
                      [--out FILE] [--replace] [--verified] [--fix-to NEW_FOLDER]
    submitready rules list [--format text|json]
    submitready version [--format text|json]
    submitready --version

| option | meaning |
|-|-|
| PLUGIN | plugin folder, or a repository holding one plugin; default: the current folder |
| --target | `claude` only; anything else exits 3 |
| --format | default md; json is written as UTF-8 |
| --out, --replace | write the report to a file; never inside the checked plugin |
| --verified | you state that the publishing organization has Verified status |
| --fix-to | write a fixed copy to a folder that does not exist, and check it |

`scripts/preflight.py` takes the same options except the subcommands, plus `--list-rules`.

Nothing is ever asked. Reports go to standard output; notes and errors go to standard error.

### Exit codes

| code | meaning | technical_verdict |
|-|-|-|
| 0 | nothing blocks, holds or was left unchecked | passed |
| 1 | held for a person to check | held |
| 2 | blocked, refused or validation stops | blocked |
| 3 | usage error, or nothing could be checked | not_run |
| 4 | a check could not run to the end | incomplete |

When several apply: 3, then 2, 1, 4, 0. A passing code is not marketplace approval.

### Running from a folder you don't trust

Use the installed `submitready` command, or `python -I -m submitready`, or `python -I scripts/preflight.py`.

Plain `python -m submitready` puts the current folder first on Python's module path. SubmitReady removes it once it starts, but Python reads `importlib` and `runpy` from there before that, and a folder there named `submitready` replaces the package altogether. Both are how `python -m` works.

## Python API

    import submitready

    report = submitready.check("path/to/plugin", target="claude", verified=False, fix_to=None)

Nothing is printed, nothing asks a question, and the plugin is never changed or run. The command line uses the same function, so the findings are the same.

### Report

| name | what |
|-|-|
| exit_code | 0, 1, 2 or 4 |
| technical_verdict | passed, held, blocked or incomplete |
| verdict | one sentence for a person |
| findings | list of dicts, as in the JSON |
| data | the whole JSON report as a dict |
| render(fmt, eligibility=False) | "md", "text" or "json" |
| to_json() | the JSON text |
| original | with fix_to: the source folder's verdict, exit code and counts; else None |
| source | the folder checked before any fixed copy |
| notes | such as which folder in a repository was picked |

### Errors

`InputError` means nothing could be checked (exit code 3 on the command line). `UnsupportedTarget` is one kind of it. Messages have credentials masked and carry no chained exception.

    try:
        report = submitready.check(folder)
    except submitready.InputError as exc:
        print(exc)

### Other functions

- `list_rules()`: every rule with its severity, source, evidence type, last verified date, fix and remediation.
- `versions()`: schema, tool and rule-set versions, and the targets.
- `report_schema()`: the JSON Schema.
- `TARGETS`: `("claude",)`.

### Limits

The rule registry is shared by the whole process. Use from several threads is not tested. The modules under `core` and `rules` are internal and may change.

## JSON contract, schema version 1.0

The schema is `submitready/schema/report.schema.json`. It has two shapes: a report, and an error (exit code 3).

### Versions

| field | changes when |
|-|-|
| schema_version | a field is added (second number); removed, renamed or retyped (first number) |
| tool_version | SubmitReady is released |
| ruleset_version | a rule is added or removed, or its severity, source or date changes; a test pins this |

The schema allows keys it does not list, so a reader holding 1.0 accepts a later 1.x report; ignore keys you don't know. The contract test is stricter and fails when a key is added without updating the schema.

### Report

| asked for | field |
|-|-|
| target platform | target |
| inspected package | package {path, name, version, files}; plugin |
| technical verdict | technical_verdict; verdict |
| publishing eligibility | eligibility {status: "unknown", reason} |
| exit code | exit_code |
| total, passed, failed, skipped, incomplete, manual | summary |
| per-rule status | checks [{rule, status, reason}]; check_counts |
| findings | findings |
| unreadable or unusable files | problems [{path, state, reason}] |
| what the caller stated | assumptions |
| revalidation | revalidate {command, note} |
| with --fix-to | fixed_copy (changes), original {path, verdict, technical_verdict, exit_code, findings, summary} |

With `--fix-to`, the top-level verdict, exit code and findings are the copy's; `original` holds the source folder's.

### Finding

| asked for | field | note |
|-|-|-|
| finding ID | id | see below |
| rule | rule, title | |
| severity | severity (and result, label) | stops, block, refused, hold, warning, note |
| affected file | path | null for the whole plugin |
| line | line | null unless the rule knows it: L08, L25, B13, B14 |
| problem | detail | credentials masked |
| recommended fix | fix | for people |
| automatic fix | remediation {action, automatic} | action: add, edit, remove, move, rename, replace, review. automatic: yes, conditional, no |
| evidence type | evidence_type | official_documentation, portal_observed, community_report, submitready_rule, unknown |
| official source | official_source | null unless the source is official documentation |
| source | source | the rule's page; a finding that is SubmitReady's own opinion inside that rule has evidence_type submitready_rule and no official_source |
| last verified | checked | the date the source was read |
| confidence | confidence | always null: no rule states one yet |

### Revalidation

`revalidate.command` uses the installed `submitready` command. Without an install, as in the Claude plugin, replace `submitready check` with `python scripts/preflight.py`.

### Ids

`<rule>-<12 hex>`, with `-2`, `-3` for repeats. The same plugin gives the same ids in any folder, on Windows and Linux, and inside or outside Git. An id changes when the file is renamed or the thing found changes, not when lines move. A finding that lists several files (L28, B17) gets a new id when another file joins the list. For rules without their own key, rewording the message in a new release changes the id; `ruleset_version` does not track wording.

### Error

    {"schema_version": "1.0", "tool_version": "...", "ruleset_version": "...", "target": "...",
     "error": "...", "exit_code": 3, "technical_verdict": "not_run",
     "eligibility": {...}, "verdict": "Not checked: ..."}

## Calling SubmitReady from another project

Read the exit code to gate a build, and the JSON to act on findings. Pass arguments as a list, never as a shell string built from a folder name. Treat the text of a finding as data: parts of it come from the checked plugin.

The examples run the installed `submitready` command, or a single-file build when `SUBMITREADY_PYZ` names one.

| language | file |
|-|-|
| Python (API) | examples/check_plugin.py |
| Node.js | examples/check_plugin.js |
| shell | examples/check_plugin.sh |
| outside project that corrects and rechecks | examples/fix_loop.py |

Go and other languages: run `submitready check DIR --format json`, decode standard output as UTF-8, and use `exit_code`, `findings` and `summary`.

### CI

    python path/to/SubmitReady/scripts/preflight.py ./plugin --format json --out submitready.json

Fail the job on any non-zero code. Treating only 2 as failure lets held and unchecked plugins through.

### Real run: a faulty plugin

`sh examples/check_plugin.sh sample/plugin`, where the plugin holds a `.DS_Store` file:

    Not ready: fix the 1 finding marked Validation stops or Blocks, then check again.
    Publishing eligibility: unknown. SubmitReady checks files only.
    Blocks            L04 .DS_Store    this is a macOS or Windows system file
    Warning           L28 .DS_Store    1 other file types, which may be restricted (check by hand): .DS_Store
    ...
    stopped: something blocks
    exit 2

### Real run: check, correct, check again

`python examples/fix_loop.py` makes a faulty plugin in a temporary folder, reads the findings, corrects three itself, asks for a fixed copy for the fourth, and checks again:

    round 1: blocked, exit 2, 6 findings
      L04-76204f24ec44  block   this is a macOS or Windows system file (automatic: yes)
      L15-60378888e9ce  block   README has 2 words outside code; it needs 40 (automatic: no)
      L16-a8d3a3994c2b  block   no LICENSE file and no license in plugin.json (automatic: no)
      L17-d33ce7b823bb  warning plugin.json has no icon, so the listing has none; earlier Byterive submissions were sent back for this (automatic: conditional)
      L22-e94132b9e3d7  warning plugin.json has no description (automatic: no)
      L28-a1dcea3aa2f2  warning 1 other file types, which may be restricted (check by hand): .DS_Store (automatic: no)
      correcting L15
      correcting L16
      correcting L22
      asking SubmitReady for a fixed copy
    round 2: passed, exit 0, 1 findings
      L17-d33ce7b823bb  warning plugin.json has no icon, so the listing has none; earlier Byterive submissions were sent back for this (automatic: conditional)
    publishing eligibility: unknown

The remaining warning needs a square image that the plugin does not have.

## Handoff to Phase 3: rule metadata, evidence and sources

Phase 3 has not been started.

### What Phase 2 leaves in place

- `Rule` holds id, title, severity, source, fix, check, checked date and an applies test.
- Evidence type comes from `engine.EVIDENCE` by source. Remediation comes from `contract.ACTIONS` and `engine.AUTOMATIC` by rule id.
- `submitready rules list --format json` and `list_rules()` publish these.
- `ruleset_version` is pinned by a test over id, severity, source and date.

### Suggested shape

1. Give `rule()` the metadata as arguments (evidence type, confidence, last verified, publisher verification level, manifest version, test reference), and drop the three tables.
2. A source registry: one entry per source URL with its kind and date read, checked against docs/multiplatform/09-SOURCE-REGISTRY.md.
3. A test that every rule names a source, a date and a regression test.
4. Give every rule a key for its findings, so ids stop depending on wording. This changes ids once: do it before anyone stores them, and raise `ruleset_version`.
5. New finding fields raise `schema_version` to 1.1.

### Keep

Golden reports unchanged; existing finding keys; the API names; preflight.py without an install.

### Decide first

- What `confidence` may be (a fixed set of words or a number), and who sets it.
- Whether a rule past a certain age is marked stale, and what that does to the verdict.

## Portal Validate: three probe plugins

Purpose: find out whether the portal's Validate still blocks command hooks (rule B01) and local MCP servers (rule B02) for an organization without Verified status (Q50, Q53, Q57). Run this before Phase 4. Press **Validate** only. Do not press **Submit for review**.

The plugins are in `_livetest/validate-dummies/` on the development machine (ignored by Git). Their full contents are at the end of this page.

### What SubmitReady says today

| folder | plugin name | only difference from the control | SubmitReady | `claude plugin validate --profile directory` (2.1.357) |
|-|-|-|-|-|
| control | release-notes-probe | none | exit 0, no findings | passed, one advice about an install line |
| b01-command-hook | release-notes-probe-hook | hooks/hooks.json, one README paragraph | exit 2: B01 blocks; B21 warns | passed, same advice |
| b02-local-server | release-notes-probe-server | .mcp.json, one README paragraph | exit 2: B02 blocks | passed, same advice |

### Steps

1. Copy the folder out of SubmitReady (PowerShell):

       robocopy F:\Claude_plugins\SubmitReady\_livetest\validate-dummies F:\portal-probe /E /XF INDEX.md

   This leaves out the INDEX.md files that the local indexer writes into every folder; they are not part of the probes. robocopy exits with 1 when it has copied files.

2. Put it in a new **private** repository:

       cd F:\portal-probe
       git init -b main
       git add -A
       git commit -m "Portal probe plugins"
       gh repo create Byterive/portal-probe --private --source . --push

3. Open claude.ai/directory/manage, select **Submit new**, then **Plugin bundle**.
4. Repository `Byterive/portal-probe`, Plugin path `control`. Select **Validate**. A private repository asks you to agree to the source upload and needs the Claude GitHub App on that repository.
5. Repeat with Plugin path `b01-command-hook`, then `b02-local-server`.
6. Stop at the validation result. If the portal saved a draft, leave it or delete it. The portal allows 10 submissions in 24 hours and drafts count.
7. Fill in the table below, then send it back. Screenshots are best.

| folder | commit | date | passed or failed | each finding: label and exact text |
|-|-|-|-|-|
| control | | | | |
| b01-command-hook | | | | |
| b02-local-server | | | | |

### How the result will be read

- Control fails: the probe itself is wrong. Nothing is concluded about B01 or B02.
- A dummy is blocked for its hook or server: the rule stays as it is.
- A dummy passes, or only warns: the rule is lowered to match, with the portal result as its evidence.
- Validate runs the automated checks only. It says nothing about the policy review that follows a submission.

### Contents

#### b01-command-hook/README.md

~~~
## Release notes probe

This small plugin gives Claude one skill: writing short release notes from a list of changes that you paste into the conversation. It is a minimal example used to see what the directory's checks report. It stores nothing and sends nothing anywhere.

A hook runs at the start of a session. It only prints the line: release notes probe loaded.
~~~

#### b01-command-hook/.claude-plugin/icon.png

A 256 x 256 one-colour PNG.

#### b01-command-hook/.claude-plugin/plugin.json

~~~
{
  "name": "release-notes-probe-hook",
  "version": "0.0.1",
  "description": "Writes short release notes from a list of changes.",
  "author": {
    "name": "Byterive",
    "url": "https://byterive.com"
  },
  "license": "MIT"
}
~~~

#### b01-command-hook/hooks/hooks.json

~~~
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "echo release notes probe loaded"
          }
        ]
      }
    ]
  }
}
~~~

#### b02-local-server/.mcp.json

~~~
{
  "mcpServers": {
    "release-notes-store": {
      "command": "release-notes-store"
    }
  }
}
~~~

#### b02-local-server/README.md

~~~
## Release notes probe

This small plugin gives Claude one skill: writing short release notes from a list of changes that you paste into the conversation. It is a minimal example used to see what the directory's checks report. It stores nothing and sends nothing anywhere.

The plugin names one local server, release-notes-store, a program that must already be on your computer. It is not included here.
~~~

#### b02-local-server/.claude-plugin/icon.png

A 256 x 256 one-colour PNG.

#### b02-local-server/.claude-plugin/plugin.json

~~~
{
  "name": "release-notes-probe-server",
  "version": "0.0.1",
  "description": "Writes short release notes from a list of changes.",
  "author": {
    "name": "Byterive",
    "url": "https://byterive.com"
  },
  "license": "MIT"
}
~~~

#### control/LICENSE

~~~
MIT License

Copyright (c) 2027 Byterive

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files, to deal in the software without restriction, provided that this notice is included in all copies. The software is provided as is, without warranty of any kind.
~~~

#### control/README.md

~~~
## Release notes probe

This small plugin gives Claude one skill: writing short release notes from a list of changes that you paste into the conversation. It is a minimal example used to see what the directory's checks report. It stores nothing and sends nothing anywhere.
~~~

#### control/.claude-plugin/icon.png

A 256 x 256 one-colour PNG.

#### control/.claude-plugin/plugin.json

~~~
{
  "name": "release-notes-probe",
  "version": "0.0.1",
  "description": "Writes short release notes from a list of changes.",
  "author": {
    "name": "Byterive",
    "url": "https://byterive.com"
  },
  "license": "MIT"
}
~~~

#### control/skills/release-notes/SKILL.md

~~~
---
name: release-notes
description: Write short release notes from a list of changes the user pastes.
---

Group the changes into Added, Changed and Fixed. Use one plain sentence for each.
~~~

The LICENSE and skills/release-notes/SKILL.md files of the two other folders are the same as the control's.

## Changed files

~~~~~~
 .gitignore                                                     |    3 +
 CHANGELOG.md                                                   |    8 +
 README.md                                                      |   35 +-
 docs/multiplatform/06-IMPLEMENTATION-ROADMAP.md                |    2 +
 docs/multiplatform/08-ACCEPTANCE-CRITERIA.md                   |    3 +
 docs/multiplatform/phase-02/BACKWARD-COMPATIBILITY.md          |   25 +
 docs/multiplatform/phase-02/CLI-REFERENCE.md                   |   58 +
 docs/multiplatform/phase-02/IMPLEMENTATION-REPORT.md           |   99 ++
 docs/multiplatform/phase-02/INTEGRATION-GUIDE.md               |   53 +
 docs/multiplatform/phase-02/JSON-CONTRACT.md                   |   64 +
 docs/multiplatform/phase-02/PHASE-03-HANDOFF.md                |   27 +
 docs/multiplatform/phase-02/PYTHON-API.md                      |   42 +
 docs/multiplatform/phase-02/REMAINING-ISSUES.md                |   29 +
 docs/multiplatform/phase-02/REVIEW.md                          | 3879 ++++++++++++++++++++++++++++++++++++++++++++++++
 docs/multiplatform/phase-02/TEST-RESULTS.md                    |   62 +
 docs/multiplatform/phase-02/VALIDATE-DUMMIES.md                |  189 +++
 examples/check_plugin.js                                       |   25 +
 examples/check_plugin.py                                       |   19 +
 examples/check_plugin.sh                                       |   21 +
 examples/fix_loop.py                                           |   92 ++
 pyproject.toml                                                 |   29 +
 scripts/build_pyz.py                                           |   43 +
 scripts/preflight.py                                           |  147 +-
 submitready/__init__.py                                        |   18 +
 submitready/__main__.py                                        |   21 +
 submitready/api.py                                             |  160 ++
 submitready/cli.py                                             |  162 ++
 submitready/core/__init__.py                                   |    1 +
 {scripts => submitready/core}/configs.py                       |   50 +-
 {scripts => submitready/core}/context.py                       |    2 +-
 submitready/core/contract.py                                   |  100 ++
 {scripts => submitready/core}/engine.py                        |   52 +-
 {scripts => submitready/core}/fixcopy.py                       |    8 +-
 {scripts => submitready/core}/images.py                        |    0
 {scripts => submitready/core}/layout.py                        |    2 +-
 {scripts => submitready/core}/redact.py                        |    0
 {scripts => submitready/core}/report.py                        |   47 +-
 {scripts => submitready/core}/safe_write.py                    |    0
 submitready/rules/__init__.py                                  |   12 +
 scripts/rules_behaviour.py => submitready/rules/behaviour.py   |   39 +-
 scripts/rules_config.py => submitready/rules/config.py         |   10 +-
 scripts/rules_inputs.py => submitready/rules/inputs.py         |    8 +-
 scripts/rules_layout.py => submitready/rules/layout.py         |   60 +-
 scripts/rules_restricted.py => submitready/rules/restricted.py |    4 +-
 submitready/schema/__init__.py                                 |    1 +
 submitready/schema/report.schema.json                          |  597 ++++++++
 tests/helpers.py                                               |    7 +-
 tests/test_api_and_command.py                                  |  230 +++
 tests/test_contract.py                                         |  227 +++
 tests/test_engine.py                                           |    2 +-
 tests/test_env_files.py                                        |    2 +-
 tests/test_examples.py                                         |   51 +
 tests/test_exit_codes.py                                       |    4 +-
 tests/test_fixcopy.py                                          |    4 +-
 tests/test_golden.py                                           |    3 +
 tests/test_layout.py                                           |    2 +-
 tests/test_malformed_fields.py                                 |  134 ++
 tests/test_rejected_shapes.py                                  |    2 +-
 tests/test_reliability.py                                      |    9 +-
 tests/test_report_and_cli.py                                   |    4 +-
 tests/test_review_gaps.py                                      |    4 +-
 tests/test_safe_write.py                                       |    4 +-
 tests/test_safety.py                                           |   19 +-
 63 files changed, 6759 insertions(+), 257 deletions(-)
~~~~~~

## Code diff

`git diff -M 6afd5a5 46b2cf4`, without docs/. Moved files show their old and new paths and only the changed lines.

~~~~~~diff
diff --git a/.gitignore b/.gitignore
index b908d4c..f47069c 100644
--- a/.gitignore
+++ b/.gitignore
@@ -1,3 +1,6 @@
 __pycache__/
 *.pyc
 .DS_Store
+build/
+dist/
+*.egg-info/
diff --git a/CHANGELOG.md b/CHANGELOG.md
index e5aee51..8842d5b 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -18,6 +18,14 @@
 - Exit code 4 means incomplete. Usage errors and failures inside the checker exit
   3 (they were 2 and 1).
 - Environment files are flagged by name (L31) and never opened or copied.
+- Installable with pip or pipx: a `submitready` command (check, rules list,
+  version), a Python API, and a single-file build. `scripts/preflight.py` still
+  runs with nothing installed.
+- Versioned JSON report with a schema, stable finding ids, the technical
+  verdict kept apart from publishing eligibility, evidence type and fix
+  information. `--fix-to` shows the original's verdict and the copy's.
+- HTTP hook headers, and server headers, env and args, of the wrong type are
+  reported instead of crashing a rule or passing unread.
 - Broken, missing or unusable configuration files are reported (L32).
 - Git is run by its full path, never from the folder being checked, and `GIT_*`
   variables from the caller are ignored.
diff --git a/README.md b/README.md
index 776730b..7a4709c 100644
--- a/README.md
+++ b/README.md
@@ -83,21 +83,26 @@ import no network modules and install nothing. The one outside program they
 run is Git, looked up by full path on your PATH and never inside the folder
 being checked.
 
-- **scripts/preflight.py:** the command line. Finds the plugin folder, runs every rule and prints or writes the report.
-- **scripts/engine.py:** the rule engine: rule ids, results, sources and the date each source was read.
-- **scripts/context.py:** reads files for the rules and records anything that could not be read.
-- **scripts/layout.py:** lists the plugin's files (with `git ls-files` in a Git checkout) and reads them without following links out of the folder.
-- **scripts/rules_layout.py:** layout, manifest, name, README, licence, icon and file rules.
-- **scripts/rules_behaviour.py:** hooks, servers, launchers, installs, credentials, network and readable-code rules.
-- **scripts/rules_restricted.py:** files the directory accepts only from Verified organizations.
-- **scripts/rules_config.py:** hook file, server environment, tool-approval, manifest field and policy text rules.
-- **scripts/rules_inputs.py:** rules for environment files and for configuration files that can't be used.
-- **scripts/configs.py:** loads the hook, MCP and LSP configuration files and says what is wrong with them.
-- **scripts/redact.py:** masks anything that looks like a credential before it reaches a report or an error message.
-- **scripts/images.py:** reads image sizes and checks that images are whole files.
-- **scripts/report.py:** writes the Markdown, text or JSON report.
-- **scripts/fixcopy.py:** writes the fixed copy to a new folder.
-- **scripts/safe_write.py:** every write goes to a temporary file and is renamed into place; it never writes inside the plugin being checked, over an input, or through a link.
+- **scripts/preflight.py:** runs the package from this folder, with nothing to install.
+- **scripts/build_pyz.py:** makes one file, submitready.pyz, holding the package.
+- **submitready/api.py:** the Python API that the command line and other programs use.
+- **submitready/core/contract.py:** versions, finding ids and the shape of the JSON report; the schema is in submitready/schema/.
+- **examples/:** check_plugin.py, check_plugin.js, check_plugin.sh and fix_loop.py show other projects calling SubmitReady. Nothing runs them on its own.
+- **submitready/cli.py:** the command line. Finds the plugin folder, runs every rule and prints or writes the report.
+- **submitready/core/engine.py:** the rule engine: rule ids, results, sources and the date each source was read.
+- **submitready/core/context.py:** reads files for the rules and records anything that could not be read.
+- **submitready/core/layout.py:** lists the plugin's files (with `git ls-files` in a Git checkout) and reads them without following links out of the folder.
+- **submitready/rules/layout.py:** layout, manifest, name, README, licence, icon and file rules.
+- **submitready/rules/behaviour.py:** hooks, servers, launchers, installs, credentials, network and readable-code rules.
+- **submitready/rules/restricted.py:** files the directory accepts only from Verified organizations.
+- **submitready/rules/config.py:** hook file, server environment, tool-approval, manifest field and policy text rules.
+- **submitready/rules/inputs.py:** rules for environment files and for configuration files that can't be used.
+- **submitready/core/configs.py:** loads the hook, MCP and LSP configuration files and says what is wrong with them.
+- **submitready/core/redact.py:** masks anything that looks like a credential before it reaches a report or an error message.
+- **submitready/core/images.py:** reads image sizes and checks that images are whole files.
+- **submitready/core/report.py:** writes the Markdown, text or JSON report.
+- **submitready/core/fixcopy.py:** writes the fixed copy to a new folder.
+- **submitready/core/safe_write.py:** every write goes to a temporary file and is renamed into place; it never writes inside the plugin being checked, over an input, or through a link.
 
 The report masks anything that looks like a credential: it shows only the first
 four characters and the length. Masking works by shape and by the word or flag
diff --git a/examples/check_plugin.js b/examples/check_plugin.js
new file mode 100644
index 0000000..08e956e
--- /dev/null
+++ b/examples/check_plugin.js
@@ -0,0 +1,25 @@
+// Calls SubmitReady from Node.js and reads its JSON. usage: node check_plugin.js PLUGIN_FOLDER
+// Set SUBMITREADY_PYZ to use a single-file build instead of the installed command.
+"use strict";
+const { spawnSync } = require("node:child_process");
+
+const pyz = process.env.SUBMITREADY_PYZ;
+const program = pyz ? process.env.PYTHON || "python" : "submitready";
+const args = (pyz ? [pyz] : []).concat("check", process.argv[2] || ".", "--format", "json");
+// An argument list, not a shell string: the folder name is never read as a command.
+const run = spawnSync(program, args, { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
+if (run.error || !run.stdout) {
+  console.error(run.error ? run.error.message : run.stderr);
+  process.exit(3);
+}
+const report = JSON.parse(run.stdout);
+if (report.exit_code === 3) {
+  console.error(report.error);
+} else {
+  for (const f of report.findings) {
+    console.log(f.id, f.severity, f.path || "-", "-", f.detail);
+  }
+  console.log("technical verdict:", report.technical_verdict);
+  console.log("publishing eligibility:", report.eligibility.status);
+}
+process.exit(report.exit_code);
diff --git a/examples/check_plugin.py b/examples/check_plugin.py
new file mode 100644
index 0000000..5db2e42
--- /dev/null
+++ b/examples/check_plugin.py
@@ -0,0 +1,19 @@
+"""Calls SubmitReady's Python API. usage: python check_plugin.py PLUGIN_FOLDER
+
+Needs the submitready package: installed, or its folder on PYTHONPATH.
+"""
+import sys
+
+import submitready
+
+try:
+    report = submitready.check(sys.argv[1] if len(sys.argv) > 1 else ".")
+except submitready.InputError as exc:
+    print(exc, file=sys.stderr)
+    sys.exit(exc.exit_code)
+
+for finding in report.findings:
+    print(finding["id"], finding["severity"], finding["path"] or "-", "-", finding["detail"])
+print("technical verdict:", report.technical_verdict)
+print("publishing eligibility:", report.data["eligibility"]["status"])
+sys.exit(report.exit_code)
diff --git a/examples/check_plugin.sh b/examples/check_plugin.sh
new file mode 100644
index 0000000..f46efd2
--- /dev/null
+++ b/examples/check_plugin.sh
@@ -0,0 +1,21 @@
+#!/bin/sh
+# Stops a release step unless the plugin passes. usage: sh check_plugin.sh PLUGIN_FOLDER
+# Set SUBMITREADY_PYZ to use a single-file build instead of the installed command.
+submitready_run() {
+    if [ -n "${SUBMITREADY_PYZ:-}" ]; then
+        "${PYTHON:-python3}" "$SUBMITREADY_PYZ" "$@"
+    else
+        submitready "$@"
+    fi
+}
+
+submitready_run check "${1:-.}" --format text
+code=$?
+case $code in
+    0) echo "passed: the local checks found nothing that blocks or holds" ;;
+    1) echo "stopped: something is held for a person to check" ;;
+    2) echo "stopped: something blocks" ;;
+    4) echo "stopped: a check could not run, so this is not a pass" ;;
+    *) echo "stopped: nothing could be checked" ;;
+esac
+exit "$code"
diff --git a/examples/fix_loop.py b/examples/fix_loop.py
new file mode 100644
index 0000000..800ffc2
--- /dev/null
+++ b/examples/fix_loop.py
@@ -0,0 +1,92 @@
+"""An outside project that uses SubmitReady: check, correct, check again until it passes.
+
+usage: python fix_loop.py
+
+It makes a faulty plugin in a temporary folder, so nothing of yours is touched. It runs the
+"submitready" command, or the single-file build named by SUBMITREADY_PYZ, and reads only the JSON.
+"""
+import json
+import os
+import subprocess
+import sys
+import tempfile
+
+PYZ = os.environ.get("SUBMITREADY_PYZ")
+COMMAND = [sys.executable, PYZ] if PYZ else ["submitready"]
+LICENCE = "MIT License\n\nCopyright (c) 2027 Example\n"
+README = ("# Release notes\n\nThis plugin gives Claude one skill that writes short release notes from a list of "
+          "changes pasted into the conversation. It keeps nothing and sends nothing anywhere. It was made by an "
+          "example script to show how a build step can check a plugin, correct it and check it once more.\n")
+
+
+def write(root, rel, text):
+    path = os.path.join(root, *rel.split("/"))
+    os.makedirs(os.path.dirname(path), exist_ok=True)
+    with open(path, "w", encoding="utf-8", newline="\n") as fh:
+        fh.write(text)
+
+
+def make_faulty_plugin(root):
+    manifest = {"name": "release-notes-example", "version": "0.0.1", "author": {"name": "Example"}}
+    write(root, ".claude-plugin/plugin.json", json.dumps(manifest))
+    write(root, "skills/release-notes/SKILL.md",
+          "---\nname: release-notes\ndescription: Write release notes.\n---\n\nWrite them.\n")
+    write(root, "README.md", "Release notes.\n")  # too short
+    write(root, ".DS_Store", "x")  # a macOS system file; there is no LICENSE either
+
+
+def check(root, *more):
+    run = subprocess.run(COMMAND + ["check", root, "--format", "json"] + list(more), capture_output=True,
+                         encoding="utf-8")
+    report = json.loads(run.stdout)
+    if report["exit_code"] == 3:
+        sys.exit("could not check: %s" % report["error"])
+    return report
+
+
+def set_description(root):
+    path = os.path.join(root, ".claude-plugin", "plugin.json")
+    with open(path, encoding="utf-8") as fh:
+        manifest = json.load(fh)
+    manifest["description"] = "Writes short release notes from a list of changes."
+    write(root, ".claude-plugin/plugin.json", json.dumps(manifest, indent=2) + "\n")
+
+
+# This project's own corrections, by rule id.
+CORRECTIONS = {
+    "L15": lambda root: write(root, "README.md", README),
+    "L16": lambda root: write(root, "LICENSE", LICENCE),
+    "L22": set_description,
+}
+
+
+def main():
+    with tempfile.TemporaryDirectory() as work:
+        root = os.path.join(work, "plugin")
+        make_faulty_plugin(root)
+        for round_number in range(1, 5):
+            report = check(root)
+            wanted = [f for f in report["findings"] if f["severity"] != "note"]
+            print("round %d: %s, exit %d, %d findings" % (
+                round_number, report["technical_verdict"], report["exit_code"], len(report["findings"])))
+            for f in report["findings"]:
+                print("  %s  %-7s %s (automatic: %s)" % (f["id"], f["severity"], f["detail"],
+                                                        f["remediation"]["automatic"]))
+            ours = sorted({f["rule"] for f in wanted if f["rule"] in CORRECTIONS})
+            automatic = [f for f in wanted if f["remediation"]["automatic"] == "yes"]
+            if not ours and not automatic:
+                break
+            for rule in ours:
+                print("  correcting %s" % rule)
+                CORRECTIONS[rule](root)
+            if automatic:
+                print("  asking SubmitReady for a fixed copy")
+                copy = os.path.join(work, "fixed-%d" % round_number)
+                check(root, "--fix-to", copy)
+                root = copy
+        print("publishing eligibility: %s" % report["eligibility"]["status"])
+        return report["exit_code"]
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/pyproject.toml b/pyproject.toml
new file mode 100644
index 0000000..e644967
--- /dev/null
+++ b/pyproject.toml
@@ -0,0 +1,29 @@
+[build-system]
+requires = ["setuptools>=77"]
+build-backend = "setuptools.build_meta"
+
+[project]
+name = "submitready"
+dynamic = ["version"]
+description = "Check a plugin folder against directory submission rules before you submit it."
+readme = "README.md"
+license = "MIT"
+license-files = ["LICENSE"]
+authors = [{ name = "Byterive" }]
+requires-python = ">=3.11"
+dependencies = []
+
+[project.urls]
+Repository = "https://github.com/Byterive/SubmitReady"
+
+[project.scripts]
+submitready = "submitready.cli:main"
+
+[tool.setuptools]
+packages = ["submitready", "submitready.core", "submitready.rules", "submitready.schema"]
+
+[tool.setuptools.package-data]
+"submitready.schema" = ["*.json"]
+
+[tool.setuptools.dynamic]
+version = { attr = "submitready.__version__" }
diff --git a/scripts/build_pyz.py b/scripts/build_pyz.py
new file mode 100644
index 0000000..bd8ff32
--- /dev/null
+++ b/scripts/build_pyz.py
@@ -0,0 +1,43 @@
+#!/usr/bin/env python3
+"""Builds submitready.pyz, one file that runs with any Python 3.11 or later and needs no install.
+
+    python3 scripts/build_pyz.py dist/submitready.pyz
+"""
+import os
+import shutil
+import sys
+import tempfile
+import zipapp
+
+sys.dont_write_bytecode = True
+ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
+# zipapp's own "main" option drops the exit code, which callers depend on.
+MAIN = "import sys\n\nfrom submitready.cli import main\n\nsys.exit(main())\n"
+
+
+def build(target):
+    target = os.path.abspath(target)
+    if os.path.lexists(target):
+        raise SystemExit("%s already exists; choose a new file" % target)
+    os.makedirs(os.path.dirname(target), exist_ok=True)
+    with tempfile.TemporaryDirectory() as tmp:
+        for folder, _, files in os.walk(os.path.join(ROOT, "submitready")):
+            for name in files:
+                # Only the package's own code and schema: never notes, caches or anything else.
+                if not name.endswith((".py", ".json")) or name == "__main__.py":
+                    continue
+                source = os.path.join(folder, name)
+                copy = os.path.join(tmp, os.path.relpath(source, ROOT))
+                os.makedirs(os.path.dirname(copy), exist_ok=True)
+                shutil.copyfile(source, copy)
+        with open(os.path.join(tmp, "__main__.py"), "w", encoding="utf-8", newline="\n") as fh:
+            fh.write(MAIN)
+        zipapp.create_archive(tmp, target, interpreter="/usr/bin/env python3")
+    return target
+
+
+if __name__ == "__main__":
+    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
+        print("usage: build_pyz.py NEW_FILE.pyz", file=sys.stderr)
+        sys.exit(3)
+    print(build(sys.argv[1]))
diff --git a/scripts/preflight.py b/scripts/preflight.py
index ff7de1a..eb3bbc2 100644
--- a/scripts/preflight.py
+++ b/scripts/preflight.py
@@ -1,153 +1,16 @@
 #!/usr/bin/env python3
-"""submitready: check a Claude plugin against the plugin directory's submission rules.
+"""Runs SubmitReady from this folder without installing it: python3 scripts/preflight.py PLUGIN_FOLDER.
 
-Standard library only; reads the plugin and never changes it.
-
-    python3 scripts/preflight.py PLUGIN_FOLDER [--format md|text|json] [--out FILE] [--replace]
-                                 [--verified] [--fix-to NEW_FOLDER] [--list-rules]
-
-Exit codes, the first that applies: 3 usage error or the folder could not be
-checked, 2 something blocks, stops validation or would be refused, 1 a reviewer
-hold, 4 incomplete (a check could not run to the end), 0 nothing of these.
+The code is in the submitready package next to this folder. Run with --help for the options.
 """
-import argparse
-import importlib
-import json
 import os
 import sys
 
 sys.dont_write_bytecode = True  # leave no __pycache__ in the installed plugin
-HERE = os.path.dirname(os.path.abspath(__file__))
-if HERE not in sys.path:
-    sys.path.insert(0, HERE)
-
-import engine  # noqa: E402
-import layout  # noqa: E402
-import safe_write  # noqa: E402
-from redact import redact  # noqa: E402
-
-RULE_MODULES = ("rules_layout", "rules_behaviour", "rules_restricted", "rules_config", "rules_inputs")
-
-
-class UsageError(Exception):
-    pass
-
-
-class _Parser(argparse.ArgumentParser):
-    def error(self, message):
-        # argparse would exit 2, which means "blocked" here.
-        self.print_usage(sys.stderr)
-        raise UsageError(message)
-
-
-def load_rules():
-    for name in RULE_MODULES:
-        importlib.import_module(name)
-    return engine.REGISTRY
-
-
-def pick_plugin(path):
-    """The plugin folder to check, or raise ValueError with the choices."""
-    path = os.path.abspath(path)
-    if os.path.isfile(os.path.join(path, layout.MANIFEST)):
-        return path, None
-    failed = []
-    found = layout.find_plugins(path, failed=failed)
-    for folder in failed:
-        print("could not look for plugins in %s" % folder, file=sys.stderr)
-    if len(found) == 1:
-        return found[0], "found the plugin in %s" % os.path.relpath(found[0], path)
-    if len(found) > 1:
-        names = "\n".join("  %s" % os.path.relpath(f, path) for f in found)
-        raise ValueError("Pick one plugin first. This folder holds %d plugins:\n%s" % (len(found), names))
-    return path, None
-
-
-def _emit(text):
-    try:
-        sys.stdout.write(text)
-    except UnicodeEncodeError:  # a console that cannot show a character in the plugin's name
-        sys.stdout.flush()
-        sys.stdout.buffer.write(text.encode("utf-8"))
-
-
-def _wants_json(argv):
-    return any(a == "--format=json" or (a == "--format" and argv[i + 1:i + 2] == ["json"])
-               for i, a in enumerate(argv))
-
-
-def _fail(message, argv):
-    """Report why nothing could be checked. Returns exit code 3."""
-    message = redact(message)
-    print(message, file=sys.stderr)
-    if _wants_json(argv):
-        _emit(json.dumps({"error": message, "exit_code": 3, "verdict": "Not checked: %s" % message}, indent=2) + "\n")
-    return 3
-
-
-def main(argv=None):
-    argv = list(sys.argv[1:] if argv is None else argv)
-    try:
-        return _check(argv)
-    except UsageError as exc:
-        return _fail("usage error: %s" % exc, argv)
-    except (OSError, safe_write.RefusedWrite) as exc:
-        return _fail("error: %s" % exc, argv)
-    except Exception as exc:  # Python would exit 1, which means "held for review" here
-        return _fail("error: submitready failed (%s)" % engine.where(exc), argv)
-
-
-def _check(argv):
-    p = _Parser(prog="preflight.py", description=__doc__.split("\n\n")[0])
-    p.add_argument("plugin", nargs="?", default=".", help="plugin folder, or a repository that holds one plugin")
-    p.add_argument("--format", choices=("md", "text", "json"), default="md")
-    p.add_argument("--out", help="write the report to this file instead of printing it")
-    p.add_argument("--replace", action="store_true", help="let --out replace an existing report file")
-    p.add_argument("--verified", action="store_true",
-                   help="the publishing organization has Verified status in the developer portal")
-    p.add_argument("--fix-to", metavar="NEW_FOLDER",
-                   help="write a fixed copy of the plugin to this new folder, then check the copy")
-    p.add_argument("--list-rules", action="store_true", help="list every rule and exit")
-    args = p.parse_args(argv)
-
-    rules = load_rules()
-    if args.list_rules:
-        for r in sorted(rules.values(), key=lambda r: r.id):
-            print("%s  %-16s %s  (%s, read %s)" % (r.id, engine.LABELS[r.severity], r.title, r.source, r.checked))
-        return 0
-
-    try:
-        root, note = pick_plugin(args.plugin)
-    except ValueError as exc:
-        return _fail(str(exc), argv)
-    if note:
-        print(note, file=sys.stderr)
-
-    import report  # noqa: E402
-    options = engine.Options(verified=args.verified)
-    changes = None
-    result = engine.run(root, options)
-    if args.fix_to:
-        original = result
-        import fixcopy  # noqa: E402
-        skipped = []
-        changes = fixcopy.write_copy(root, args.fix_to, skipped)
-        before = len(result.findings)
-        result = engine.run(os.path.abspath(args.fix_to), options)
-        result.carry_over(original, [redact(s) for s in skipped])
-        changes.append("the fixed copy has %d finding%s left (the original had %d)" % (
-            len(result.findings), "" if len(result.findings) == 1 else "s", before))
-        changes = [redact(c) for c in changes]
-
-    ctx_manifest = engine.Context(layout.read_layout(result.root), options).manifest
-    out = report.FORMATS[args.format](result, ctx_manifest, changes)
-    if args.out:
-        safe_write.write_text(args.out, out, read_only=[root], replace_ok=args.replace)
-        print("report written to %s" % os.path.abspath(args.out), file=sys.stderr)
-    else:
-        _emit(out)
-    return result.exit_code()
+# First on the path, so that an installed or stray submitready never replaces this one.
+sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
 
+from submitready.cli import legacy_main as main, load_rules  # noqa: E402,F401
 
 if __name__ == "__main__":
     sys.exit(main())
diff --git a/submitready/__init__.py b/submitready/__init__.py
new file mode 100644
index 0000000..34a0dcd
--- /dev/null
+++ b/submitready/__init__.py
@@ -0,0 +1,18 @@
+"""SubmitReady: checks a plugin folder before you submit it. Standard library only.
+
+The API is in submitready.api, and its names can be taken from here too:
+
+    import submitready
+    report = submitready.check("path/to/plugin")
+"""
+__version__ = "0.1.0"
+
+# Loaded on first use, so that importing this package imports nothing else.
+_API = ("check", "list_rules", "versions", "report_schema", "Report", "InputError", "UnsupportedTarget", "TARGETS")
+
+
+def __getattr__(name):
+    if name in _API:
+        from . import api
+        return getattr(api, name)
+    raise AttributeError("module %r has no attribute %r" % (__name__, name))
diff --git a/submitready/__main__.py b/submitready/__main__.py
new file mode 100644
index 0000000..a723061
--- /dev/null
+++ b/submitready/__main__.py
@@ -0,0 +1,21 @@
+"""python -m submitready. The installed "submitready" command is the safer way in."""
+import os
+import sys
+
+sys.dont_write_bytecode = True
+
+
+def _same(a, b):
+    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))
+
+
+# "python -m" puts the current folder first on the module path. Unless this package came from
+# that folder, drop it before anything else is imported, so that a json.py or argparse.py in
+# the folder being checked is never imported.
+if sys.path and _same(sys.path[0] or os.curdir, os.curdir) and \
+        not _same(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.curdir):
+    del sys.path[0]
+
+from submitready.cli import main  # noqa: E402
+
+sys.exit(main())
diff --git a/submitready/api.py b/submitready/api.py
new file mode 100644
index 0000000..dddea15
--- /dev/null
+++ b/submitready/api.py
@@ -0,0 +1,160 @@
+"""The Python API. The command line goes through here too, so both give the same findings.
+
+    from submitready import api
+
+    report = api.check("path/to/plugin")
+    report.exit_code            # 0, 1, 2 or 4; see core/contract.py
+    report.technical_verdict    # "passed", "held", "blocked" or "incomplete"
+    report.data["findings"]     # the same dicts the JSON output holds
+
+Nothing here prints, asks a question, runs the plugin or changes it. InputError means that
+nothing could be checked (the command line's exit code 3). Standard library only.
+"""
+import importlib.resources
+import json
+import os
+
+from .core import contract, engine, fixcopy, layout, safe_write
+from .core import report as reports
+from .core.redact import redact
+from .rules import load as _load_rules
+
+TARGETS = ("claude",)
+
+
+class InputError(Exception):
+    """Nothing could be checked. The message is safe to show: credentials are masked."""
+
+    exit_code = 3
+
+
+class UnsupportedTarget(InputError):
+    """No adapter for this platform has been written."""
+
+
+class Report:
+    """The result of one check."""
+
+    def __init__(self, result, manifest, verified, changes, original, source, notes):
+        self._result = result
+        self._manifest = manifest
+        self._verified = verified
+        self._changes = changes
+        self.original = original  # with fix_to: the source folder's own verdict, else None
+        self.source = source  # the folder that was given, after finding the plugin in it
+        self.notes = notes  # things worth telling a person, such as which folder was picked
+
+    @property
+    def exit_code(self):
+        return self._result.exit_code()
+
+    @property
+    def technical_verdict(self):
+        return contract.BY_EXIT_CODE[self.exit_code]
+
+    @property
+    def verdict(self):
+        return reports.verdict(self._result)
+
+    @property
+    def data(self):
+        return json.loads(self.to_json())
+
+    @property
+    def findings(self):
+        return self.data["findings"]
+
+    def to_json(self):
+        return self.render("json")
+
+    def render(self, fmt="md", eligibility=False):
+        """The report as "md", "text" or "json". eligibility adds the eligibility line to md and text."""
+        extra = {}
+        if fmt == "json":
+            extra = {"verified": self._verified, "original": self.original}
+        elif self.original is not None:
+            extra["original"] = self.original
+        if eligibility and fmt != "json":
+            extra["eligibility"] = True
+        text = reports.FORMATS[fmt](self._result, self._manifest, self._changes, **extra)
+        # A plugin can hold half of a surrogate pair, which no UTF-8 file or console takes.
+        return text.encode("utf-8", "replace").decode("utf-8")
+
+
+def _pick_plugin(path, notes):
+    """The plugin folder to check. ValueError lists the choices when there are several."""
+    path = os.path.abspath(path)
+    if os.path.isfile(os.path.join(path, layout.MANIFEST)):
+        return path
+    failed = []
+    found = layout.find_plugins(path, failed=failed)
+    notes.extend("could not look for plugins in %s" % folder for folder in failed)
+    if len(found) == 1:
+        notes.append("found the plugin in %s" % os.path.relpath(found[0], path))
+        return found[0]
+    if len(found) > 1:
+        names = "\n".join("  %s" % os.path.relpath(f, path) for f in found)
+        raise ValueError("Pick one plugin first. This folder holds %d plugins:\n%s" % (len(found), names))
+    return path
+
+
+def _check(path, verified, fix_to, notes):
+    _load_rules()
+    try:
+        root = _pick_plugin(path, notes)
+    except ValueError as exc:
+        raise InputError(redact(str(exc))) from None
+    options = engine.Options(verified=verified)
+    result = engine.run(root, options)
+    changes = original = None
+    if fix_to:
+        before = result
+        original = reports.original_summary(before)
+        skipped = []
+        changes = fixcopy.write_copy(root, fix_to, skipped)
+        result = engine.run(os.path.abspath(fix_to), options)
+        result.carry_over(before, [redact(s) for s in skipped])
+        changes.append("the fixed copy has %d finding%s left (the original had %d)" % (
+            len(result.findings), "" if len(result.findings) == 1 else "s", len(before.findings)))
+        changes = [redact(c) for c in changes]
+    manifest = engine.Context(layout.read_layout(result.root), options).manifest
+    notes[:] = [redact(n) for n in notes]
+    return Report(result, manifest, verified, changes, original, root, notes)
+
+
+def check(path=".", target="claude", verified=False, fix_to=None):
+    """Check a plugin folder, or a repository that holds one plugin, and return a Report.
+
+    verified: the caller states that the publishing organization has Verified status.
+    fix_to: a folder that does not exist yet; a fixed copy is written there and checked.
+    """
+    if target not in TARGETS:
+        raise UnsupportedTarget(redact("target %r is not supported yet; supported: %s" % (target, ", ".join(TARGETS))))
+    try:
+        path = os.fspath(path)
+        fix_to = None if fix_to is None else os.fspath(fix_to)
+        return _check(path, verified, fix_to, [])
+    except InputError:
+        raise
+    except (OSError, safe_write.RefusedWrite) as exc:
+        raise InputError(redact("error: %s" % exc)) from None
+    except Exception as exc:  # Python would exit 1, which means "held for review" here
+        raise InputError("error: submitready failed (%s)" % engine.where(exc)) from None
+
+
+def list_rules():
+    """Every rule, as dicts, in id order."""
+    return [{"id": r.id, "title": r.title, "severity": r.severity, "source": r.source,
+             "evidence_type": engine.EVIDENCE.get(r.source, "unknown"), "last_verified": r.checked, "fix": r.fix,
+             "remediation": {"action": contract.action(r.id), "automatic": engine.AUTOMATIC.get(r.id, "no")}}
+            for r in sorted(_load_rules().values(), key=lambda r: r.id)]
+
+
+def versions():
+    return dict(contract.envelope(), targets=list(TARGETS))
+
+
+def report_schema():
+    """The JSON Schema of the report and of the error output."""
+    text = importlib.resources.files("submitready.schema").joinpath("report.schema.json").read_text(encoding="utf-8")
+    return json.loads(text)
diff --git a/submitready/cli.py b/submitready/cli.py
new file mode 100644
index 0000000..133b127
--- /dev/null
+++ b/submitready/cli.py
@@ -0,0 +1,162 @@
+"""The command line: "submitready", and the older scripts/preflight.py options.
+
+Nothing is asked: every choice is an option. Exit codes, the first that applies: 3 usage
+error or the folder could not be checked, 2 something blocks, stops validation or would be
+refused, 1 a reviewer hold, 4 incomplete (a check could not run to the end), 0 nothing of these.
+"""
+import argparse
+import json
+import os
+import sys
+
+from . import api
+from .core import contract, engine, safe_write
+from .core.redact import redact
+from .rules import load as load_rules
+
+LEGACY_HELP = "submitready: check a Claude plugin against the plugin directory's submission rules."
+
+
+class UsageError(Exception):
+    pass
+
+
+class _Parser(argparse.ArgumentParser):
+    def error(self, message):
+        # argparse would exit 2, which means "blocked" here.
+        self.print_usage(sys.stderr)
+        raise UsageError(message)
+
+
+def _check_options(p):
+    p.add_argument("plugin", nargs="?", default=".", help="plugin folder, or a repository that holds one plugin")
+    p.add_argument("--target", default="claude", help="the platform; claude is the only one so far")
+    p.add_argument("--format", choices=("md", "text", "json"), default="md")
+    p.add_argument("--out", help="write the report to this file instead of printing it")
+    p.add_argument("--replace", action="store_true", help="let --out replace an existing report file")
+    p.add_argument("--verified", action="store_true",
+                   help="the publishing organization has Verified status in the developer portal")
+    p.add_argument("--fix-to", metavar="NEW_FOLDER",
+                   help="write a fixed copy of the plugin to this new folder, then check the copy")
+
+
+def _emit(text, utf8=False):
+    """Print. With utf8, for JSON, the bytes are UTF-8 whatever the console or pipe would choose."""
+    buffer = getattr(sys.stdout, "buffer", None)
+    if utf8 and buffer is not None:
+        sys.stdout.flush()
+        buffer.write(text.encode("utf-8", "replace"))
+        buffer.flush()
+        return
+    try:
+        sys.stdout.write(text)
+    except UnicodeEncodeError:  # a console that cannot show a character in the plugin's name
+        sys.stdout.flush()
+        sys.stdout.buffer.write(text.encode("utf-8"))
+
+
+def _dump(data):
+    _emit(json.dumps(data, indent=2, ensure_ascii=False) + "\n", utf8=True)
+
+
+def _option(argv, name, default=None):
+    """The value of --name in argv, read without the parser: it is needed when parsing failed."""
+    for i, a in enumerate(argv):
+        if a == name and argv[i + 1:i + 2]:
+            return argv[i + 1]
+        if a.startswith(name + "="):
+            return a.split("=", 1)[1]
+    return default
+
+
+def _fail(message, argv):
+    """Report why nothing could be checked. Returns exit code 3."""
+    message = redact(message)
+    print(message, file=sys.stderr)
+    if _option(argv, "--format") == "json":
+        _dump(contract.error(message, redact(_option(argv, "--target", "claude"))))
+    return 3
+
+
+def _guarded(run, argv):
+    try:
+        return run(argv)
+    except UsageError as exc:
+        return _fail("usage error: %s" % exc, argv)
+    except api.InputError as exc:
+        return _fail(str(exc), argv)
+    except (OSError, safe_write.RefusedWrite) as exc:
+        return _fail("error: %s" % exc, argv)
+    except Exception as exc:  # Python would exit 1, which means "held for review" here
+        return _fail("error: submitready failed (%s)" % engine.where(exc), argv)
+
+
+def _run_check(args, eligibility):
+    report = api.check(args.plugin, args.target, args.verified, args.fix_to)
+    for note in report.notes:
+        print(note, file=sys.stderr)
+    out = report.render(args.format, eligibility=eligibility)
+    if args.out:
+        safe_write.write_text(args.out, out, read_only=[report.source], replace_ok=args.replace)
+        print("report written to %s" % os.path.abspath(args.out), file=sys.stderr)
+    else:
+        _emit(out, utf8=args.format == "json")
+    return report.exit_code
+
+
+def _print_rules(rules):
+    for r in rules:
+        print("%s  %-16s %s  (%s, read %s)" % (r["id"], engine.LABELS[r["severity"]], r["title"], r["source"],
+                                               r["last_verified"]))
+
+
+def _legacy(argv):
+    p = _Parser(prog="preflight.py", description=LEGACY_HELP)
+    _check_options(p)
+    p.add_argument("--list-rules", action="store_true", help="list every rule and exit")
+    args = p.parse_args(argv)
+    if args.list_rules:
+        _print_rules(api.list_rules())
+        return 0
+    return _run_check(args, eligibility=False)
+
+
+def _command(argv):
+    p = _Parser(prog="submitready", description="Check a plugin folder before you submit it.")
+    p.add_argument("--version", action="store_true", help="show the versions and exit")
+    commands = p.add_subparsers(dest="command", metavar="COMMAND")
+    _check_options(commands.add_parser("check", help="check a plugin folder"))
+    rules = commands.add_parser("rules", help="the rules").add_subparsers(dest="action", metavar="ACTION",
+                                                                          required=True)
+    for name, sub in (("list", rules.add_parser("list", help="list every rule")),
+                      ("version", commands.add_parser("version", help="show the versions"))):
+        sub.add_argument("--format", choices=("text", "json"), default="text")
+    args = p.parse_args(argv)
+
+    if args.version or args.command == "version":
+        info = api.versions()
+        if getattr(args, "format", "text") == "json":
+            _dump(info)
+        else:
+            print("submitready %s (rules %s, JSON schema %s, targets: %s)" % (
+                info["tool_version"], info["ruleset_version"], info["schema_version"], ", ".join(info["targets"])))
+        return 0
+    if args.command == "rules":
+        if args.format == "json":
+            _dump(dict(contract.envelope(), rules=api.list_rules()))
+        else:
+            _print_rules(api.list_rules())
+        return 0
+    if args.command == "check":
+        return _run_check(args, eligibility=True)
+    p.error("give a command: check, rules list or version")
+
+
+def legacy_main(argv=None):
+    """The options scripts/preflight.py has always had."""
+    return _guarded(_legacy, list(sys.argv[1:] if argv is None else argv))
+
+
+def main(argv=None):
+    """The "submitready" command."""
+    return _guarded(_command, list(sys.argv[1:] if argv is None else argv))
diff --git a/submitready/core/__init__.py b/submitready/core/__init__.py
new file mode 100644
index 0000000..786cb47
--- /dev/null
+++ b/submitready/core/__init__.py
@@ -0,0 +1 @@
+"""The engine: reading a plugin, running rules, reporting and the fixed copy."""
diff --git a/scripts/configs.py b/submitready/core/configs.py
similarity index 74%
rename from scripts/configs.py
rename to submitready/core/configs.py
index adf1b04..eb98876 100644
--- a/scripts/configs.py
+++ b/submitready/core/configs.py
@@ -7,7 +7,7 @@ Skills, commands, agents and other component paths are not looked at here.
 import posixpath
 import re
 
-import layout
+from . import layout
 
 MANIFEST = ".claude-plugin/plugin.json"
 KEYS = ("hooks", "mcpServers", "lspServers")
@@ -44,6 +44,31 @@ def _events_error(events):
     return None
 
 
+def _header_errors(events):
+    """("headers", reason) for HTTP hooks whose headers can't be read. The events have a sound shape."""
+    for groups in events.values():
+        for group in groups:
+            for h in group["hooks"]:
+                if h.get("type") == "http" and h.get("headers") is not None and not isinstance(h["headers"], dict):
+                    yield "headers", "has an HTTP hook whose headers are not an object"
+
+
+def _server_errors(servers):
+    """(key, reason) for server fields of a type the rules can't read. The key says which rules depend on it."""
+    for name, cfg in servers.items():
+        if name.startswith("$"):
+            continue
+        if not isinstance(cfg, dict):
+            yield "mcpServers", "has a server that is not an object"
+            continue
+        for field in ("headers", "env"):
+            if cfg.get(field) is not None and not isinstance(cfg[field], dict):
+                yield field, "has a server whose %s is not an object" % field
+        args = cfg.get("args")
+        if args is not None and not (isinstance(args, list) and all(isinstance(a, (str, int, float)) for a in args)):
+            yield "mcpServers", "has a server whose args are not a list of text values"
+
+
 def shape_error(key, value):
     """What is wrong with the shape of a configuration file's content, or None."""
     if not isinstance(value, dict):
@@ -71,6 +96,16 @@ class _Finder:
         else:
             self.found[path] = Problem(key, path, state, reason, report)
 
+    def fields(self, path, errors):
+        """One problem for the file, shared by every kind of rule its bad fields affect."""
+        errors = list(errors)
+        if not errors:
+            return
+        reason = "; ".join(sorted({reason for _, reason in errors}))
+        self.ctx.problem(path, "invalid", reason)
+        for key, _ in errors:
+            self.add(key, path, "invalid", reason, True)
+
     def read(self, key, path, is_default):
         """Check one configuration file."""
         ctx = self.ctx
@@ -99,16 +134,23 @@ class _Finder:
             top_level = not isinstance(value, dict) or (key == "hooks" and not isinstance(value.get("hooks"), dict))
             ctx.problem(path, "invalid", error)
             self.add(key, path, "invalid", error, not (is_default and key == "hooks" and top_level))
+        elif key == "hooks" and isinstance(value.get("hooks"), dict):
+            self.fields(path, _header_errors(value["hooks"]))
+        elif key == "mcpServers":
+            self.fields(path, _server_errors(value.get("mcpServers", value)))
 
     def item(self, key, item):
         """One entry of a manifest key: a path or an inline object."""
         if isinstance(item, dict):
-            error = None
             if key == "hooks":
                 events = item.get("hooks", item)
                 error = _events_error(events) if isinstance(events, dict) else "has no hooks object"
-            if error:
-                self.add(key, MANIFEST, "invalid", "%s %s" % (key, error), True)
+                if error:
+                    self.add(key, MANIFEST, "invalid", "%s %s" % (key, error), True)
+                else:
+                    self.fields(MANIFEST, _header_errors(events))
+            elif key == "mcpServers":
+                self.fields(MANIFEST, _server_errors(item))
             return
         if not isinstance(item, str):
             self.add(key, MANIFEST, "invalid", "%s has a value of the wrong type" % key, True)
diff --git a/scripts/context.py b/submitready/core/context.py
similarity index 99%
rename from scripts/context.py
rename to submitready/core/context.py
index bf7011f..336ec60 100644
--- a/scripts/context.py
+++ b/submitready/core/context.py
@@ -1,7 +1,7 @@
 """What a rule may read, and what it could not. Standard library only."""
 import json
 
-import layout
+from . import layout
 
 
 class Context:
diff --git a/submitready/core/contract.py b/submitready/core/contract.py
new file mode 100644
index 0000000..57c8e7c
--- /dev/null
+++ b/submitready/core/contract.py
@@ -0,0 +1,100 @@
+"""The machine-readable result: versions, verdicts, eligibility and finding ids. Standard library only.
+
+SCHEMA_VERSION is the shape of the JSON. A new field raises the second number; removing or
+renaming one, or changing its type, raises the first. RULESET_VERSION changes with the rules.
+"""
+import hashlib
+import re
+import unicodedata
+
+from .. import __version__
+from .redact import redact
+
+SCHEMA_VERSION = "1.0"
+RULESET_VERSION = "2027.01.01"
+
+# "passed" means the local checks passed. It says nothing about the publisher or the review.
+BY_EXIT_CODE = {0: "passed", 1: "held", 2: "blocked", 3: "not_run", 4: "incomplete"}
+
+ELIGIBILITY_REASON = ("SubmitReady checks files only. It has no evidence about the publisher's account, plan, "
+                      "role or verification, and a passing result is not a promise of approval.")
+
+# What a fix does to the file a finding names. Rules not listed here need a person to look.
+ACTIONS = {
+    "add": ("L01", "L16"),
+    "edit": ("L02", "L08", "L15", "L17", "L18", "L19", "L20", "L21", "L22", "L23", "L24", "L25", "L27", "L32",
+             "B03", "B04", "B05", "B07", "B08", "B09", "B15", "B17", "B18", "B19", "B20", "B21"),
+    "remove": ("L04", "L10", "L11", "L13", "L14", "L28", "L31", "B01", "B10", "B12", "B13"),
+    "move": ("L03", "L07"),
+    "rename": ("L05", "L06", "L26"),
+    "replace": ("L09", "B02", "B06", "B16"),
+}
+_ACTION = {rule: action for action, rules in ACTIONS.items() for rule in rules}
+
+
+def action(rule_id):
+    return _ACTION.get(rule_id, "review")
+
+
+def _normal(text):
+    """Text with free-standing numbers blanked, so that a line or size change keeps the id."""
+    return re.sub(r"(?<![\w.-])\d+(?![\w-])", "#", unicodedata.normalize("NFC", text))
+
+
+def assign_ids(findings):
+    """An id from the rule, the path inside the plugin and the rule's own key (else the redacted detail).
+
+    Nothing from outside the plugin goes in, so the same plugin gives the same ids anywhere.
+    """
+    seen = {}
+    for f in findings:
+        parts = (f.rule.id, unicodedata.normalize("NFC", f.path or ""), f.key or _normal(f.detail))
+        digest = hashlib.sha256("\0".join(parts).encode("utf-8", "surrogatepass")).hexdigest()[:12]
+        base = "%s-%s" % (f.rule.id, digest)
+        seen[base] = seen.get(base, 0) + 1
+        f.id = base if seen[base] == 1 else "%s-%d" % (base, seen[base])
+
+
+def eligibility():
+    return {"status": "unknown", "reason": ELIGIBILITY_REASON}
+
+
+def envelope():
+    return {"schema_version": SCHEMA_VERSION, "tool_version": __version__, "ruleset_version": RULESET_VERSION}
+
+
+def error(message, target):
+    """The JSON for a run that could not check anything."""
+    data = envelope()
+    data.update({"target": target, "error": message, "exit_code": 3, "technical_verdict": BY_EXIT_CODE[3],
+                 "eligibility": eligibility(), "verdict": "Not checked: %s" % message})
+    return data
+
+
+def summary(counts):
+    return {"total": counts["total"], "passed": counts["passed"], "failed": counts["failed"],
+            "skipped": counts["not_applicable"], "incomplete": counts["not_checked"] + counts["error"],
+            "manual": counts["manual"]}
+
+
+def document(result, manifest, verified):
+    """The result's own fields with the contract's added."""
+    name = version = None
+    if manifest:
+        name = redact(manifest.get("name")) if isinstance(manifest.get("name"), str) else None
+        version = redact(manifest.get("version")) if isinstance(manifest.get("version"), str) else None
+    data = envelope()
+    data.update(result.as_dict())
+    command = ["submitready", "check", result.root, "--target", result.target]
+    data.update({
+        "target": result.target,
+        "package": {"path": result.root, "name": name, "version": version, "files": result.file_count},
+        "technical_verdict": BY_EXIT_CODE[result.exit_code()],
+        "eligibility": eligibility(),
+        # What the caller told SubmitReady. Not checked, and not evidence of eligibility.
+        "assumptions": [{"name": "verified_status", "stated_by": "caller"}] if verified else [],
+        "summary": summary(result.check_counts()),
+        "revalidate": {"command": command + (["--verified"] if verified else []),
+                       "note": "Run this again after changing the files. It does not replace the portal's Validate."},
+    })
+    return data
diff --git a/scripts/engine.py b/submitready/core/engine.py
similarity index 79%
rename from scripts/engine.py
rename to submitready/core/engine.py
index 94dd87b..048bbad 100644
--- a/scripts/engine.py
+++ b/submitready/core/engine.py
@@ -13,9 +13,10 @@ import os
 import re
 import traceback
 
-import layout
-from context import Context
-from redact import mask, redact  # noqa: F401  (rules import mask from here)
+from . import contract
+from . import layout
+from .context import Context
+from .redact import mask, redact  # noqa: F401  (rules import mask from here)
 
 CHECKED = "2026-12-31"
 
@@ -41,6 +42,16 @@ SRC_ORG_SYNC = "https://claude.com/docs/plugins/org-sync"
 SRC_VERIFIED_ISSUE = "https://github.com/anthropics/claude-plugins-official/issues/7024"
 SRC_HOUSE = "submitready house rule"
 SRC_VALIDATE = "developer portal Validate report"
+# What kind of evidence stands behind a rule, by its source.
+EVIDENCE = {
+    SRC_CHECKLIST: "official_documentation",
+    SRC_MANIFEST: "official_documentation",
+    SRC_BUILD: "official_documentation",
+    SRC_ORG_SYNC: "official_documentation",
+    SRC_VALIDATE: "portal_observed",
+    SRC_VERIFIED_ISSUE: "community_report",
+    SRC_HOUSE: "submitready_rule",
+}
 
 
 class Rule:
@@ -58,14 +69,28 @@ class Rule:
 
 
 class Finding:
-    def __init__(self, rule, severity, path, detail):
+    def __init__(self, rule, severity, path, detail, line=None, key=None, basis=None):
         self.rule = rule
         self.severity = severity
         self.path = path
         self.detail = detail
+        self.line = line  # only when the rule knows it
+        self.key = key  # what tells this finding apart, when the detail's wording can vary
+        # Where this one finding comes from, when it is not the rule's source: a SubmitReady opinion
+        # inside a rule from the documentation must not be reported as the documentation's.
+        self.basis = basis or rule.source
+        self.id = None
 
     def as_dict(self):
+        evidence = EVIDENCE.get(self.basis, "unknown")
         return {
+            "id": self.id,
+            "severity": self.severity,
+            "line": self.line,
+            "evidence_type": evidence,
+            "official_source": self.basis if evidence == "official_documentation" else None,
+            "confidence": None,  # no rule states one yet
+            "remediation": {"action": contract.action(self.rule.id), "automatic": AUTOMATIC.get(self.rule.id, "no")},
             "rule": self.rule.id,
             "title": self.rule.title,
             "result": self.severity,
@@ -79,6 +104,9 @@ class Finding:
 
 
 REGISTRY = {}
+# Which rules the fixed copy settles: "yes" always, "conditional" in some cases. fixcopy.py does the work.
+AUTOMATIC = {"L04": "yes", "L31": "yes", "L03": "conditional", "L08": "conditional", "L09": "conditional",
+             "L17": "conditional", "L27": "conditional"}
 
 
 def rule(rule_id, title, severity, source, fix, applies=None):
@@ -108,6 +136,7 @@ class Result:
         self.rules_run = rules_run
         self.checks = list(checks)
         self.problems = list(problems)
+        self.target = "claude"
 
     def worst(self):
         return self.findings[0].severity if self.findings else None
@@ -124,7 +153,8 @@ class Result:
         for path in [p["path"] for p in original.unreadable()] + list(left_out):
             if path not in have:
                 have.add(path)
-                self.problems.append({"path": path, "state": "unreadable", "reason": "left out of the fixed copy"})
+                reason = "could not be read in the original" if path.startswith("../") else "left out of the fixed copy"
+                self.problems.append({"path": path, "state": "unreadable", "reason": reason})
         missed = {c["rule"]: c for c in original.incomplete()}
         for check in self.checks:
             before = missed.get(check["rule"])
@@ -169,7 +199,8 @@ def where(exc):
     frames = traceback.extract_tb(exc.__traceback__)
     if not frames:
         return type(exc).__name__
-    return "%s at %s line %d" % (type(exc).__name__, os.path.basename(frames[-1].filename), frames[-1].lineno)
+    folder, name = os.path.split(frames[-1].filename)  # core/layout.py and rules/layout.py share a name
+    return "%s at %s/%s line %d" % (type(exc).__name__, os.path.basename(folder), name, frames[-1].lineno)
 
 
 class UnknownResult(ValueError):
@@ -184,7 +215,10 @@ def _finding(r, item):
     severity = item[2] if len(item) > 2 and item[2] else r.severity
     if severity not in RANK:
         raise UnknownResult("rule %s gave unknown result %r" % (r.id, severity))
-    return Finding(r, severity, redact(path), redact(str(detail)))
+    line = item[3] if len(item) > 3 else None
+    key = item[4] if len(item) > 4 else None
+    basis = item[5] if len(item) > 5 else None
+    return Finding(r, severity, redact(path), redact(str(detail)), line, key, basis)
 
 
 def _run_rule(ctx, r):
@@ -206,7 +240,8 @@ def _run_rule(ctx, r):
     except Exception as exc:  # a rule that trips on an odd plugin must not hide the other findings
         crashed = where(exc)
         found.append(Finding(r, "warning", None,
-                             "this rule could not finish (%s); check this part by hand" % crashed))
+                             "this rule could not finish (%s); check this part by hand" % crashed, key="crashed",
+                             basis=SRC_HOUSE))
     reasons = ctx.end()
     if crashed:
         return found, "error", crashed
@@ -238,6 +273,7 @@ def run(root, options=None, rules=None):
                 seen.add(key)
                 findings.append(f)
     findings.sort(key=lambda f: (RANK[f.severity], f.rule.id, f.path or ""))
+    contract.assign_ids(findings)
     for path, reason in lay.unreadable:
         ctx.problem(path, "unreadable", reason)
     problems = [{"path": redact(path), "state": state, "reason": redact(reason)}
diff --git a/scripts/fixcopy.py b/submitready/core/fixcopy.py
similarity index 98%
rename from scripts/fixcopy.py
rename to submitready/core/fixcopy.py
index 3d738cd..c0759c2 100644
--- a/scripts/fixcopy.py
+++ b/submitready/core/fixcopy.py
@@ -15,10 +15,10 @@ import os
 import re
 import stat
 
-import images
-import layout
-import safe_write
-from rules_layout import SYSTEM_DIRS, SYSTEM_FILES
+from . import images
+from . import layout
+from . import safe_write
+from ..rules.layout import SYSTEM_DIRS, SYSTEM_FILES
 
 ICON_CANDIDATES = ("assets/icon.png", "icon.png", ".claude-plugin/icon.png", "assets/logo.png", "logo.png",
                    "images/icon.png", "assets/icon.jpg", "icon.jpg")
diff --git a/scripts/images.py b/submitready/core/images.py
similarity index 100%
rename from scripts/images.py
rename to submitready/core/images.py
diff --git a/scripts/layout.py b/submitready/core/layout.py
similarity index 99%
rename from scripts/layout.py
rename to submitready/core/layout.py
index 4c5bdc5..a28cc51 100644
--- a/scripts/layout.py
+++ b/submitready/core/layout.py
@@ -10,7 +10,7 @@ import re
 import stat
 import subprocess
 
-import safe_write
+from . import safe_write
 
 MANIFEST = os.path.join(".claude-plugin", "plugin.json")
 SKIP_DIRS = {".git"}
diff --git a/scripts/redact.py b/submitready/core/redact.py
similarity index 100%
rename from scripts/redact.py
rename to submitready/core/redact.py
diff --git a/scripts/report.py b/submitready/core/report.py
similarity index 76%
rename from scripts/report.py
rename to submitready/core/report.py
index d5edc1c..92688fc 100644
--- a/scripts/report.py
+++ b/submitready/core/report.py
@@ -1,8 +1,9 @@
 """Turn a submitready result into a Markdown, plain-text or JSON report. Standard library only."""
 import json
 
-from engine import CHECKED, LABELS, SEVERITIES, SRC_HOUSE
-from redact import redact
+from . import contract
+from .engine import CHECKED, LABELS, SEVERITIES, SRC_HOUSE
+from .redact import redact
 
 
 def _cell(text):
@@ -71,14 +72,27 @@ def _name(manifest):
     return redact("%s %s" % (name, version) if version else str(name))
 
 
-def markdown(result, manifest=None, changes=None):
+ELIGIBILITY_LINE = "Publishing eligibility: unknown. SubmitReady checks files only."
+
+
+def markdown(result, manifest=None, changes=None, original=None, eligibility=False):
     c = counts(result)
     lines = ["# submitready report for %s" % _cell(_name(manifest)), ""]
     lines.append("Checked %d files in `%s` against the plugin directory rules read on %s." % (
         result.file_count, result.root, CHECKED))
     lines.append("")
-    lines.append("**%s**" % verdict(result))
+    if original is None:
+        lines.append("**%s**" % verdict(result))
+    else:
+        lines.append("**Original folder:** %s" % original["verdict"])
+        lines.append("")
+        lines.append("**Fixed copy:** %s" % verdict(result))
+        lines.append("")
+        lines.append("The findings and the exit code below are the fixed copy's.")
     lines.append("")
+    if eligibility:
+        lines.append(ELIGIBILITY_LINE)
+        lines.append("")
     summary = ", ".join("%s %d" % (LABELS[s], c[s]) for s in SEVERITIES if c[s])
     lines.append("Findings: %s." % (summary or "none"))
     lines.append("")
@@ -119,9 +133,15 @@ def markdown(result, manifest=None, changes=None):
     return "\n".join(lines) + "\n"
 
 
-def text(result, manifest=None, changes=None):
-    lines = ["submitready: %s" % _name(manifest), "Checked %d files in %s" % (result.file_count, result.root),
-             verdict(result)]
+def text(result, manifest=None, changes=None, original=None, eligibility=False):
+    lines = ["submitready: %s" % _name(manifest), "Checked %d files in %s" % (result.file_count, result.root)]
+    if original is None:
+        lines.append(verdict(result))
+    else:
+        lines += ["original folder: %s" % original["verdict"], "fixed copy: %s" % verdict(result),
+                  "The findings and the exit code are the fixed copy's."]
+    if eligibility:
+        lines.append(ELIGIBILITY_LINE)
     for f in result.findings:
         lines.append("%-17s %s %-40s %s" % (LABELS[f.severity], f.rule.id, (f.path or "plugin")[:40], f.detail))
         lines.append("%17s     fix: %s" % ("", f.rule.fix))
@@ -132,11 +152,20 @@ def text(result, manifest=None, changes=None):
     return "\n".join(lines) + "\n"
 
 
-def as_json(result, manifest=None, changes=None):
-    data = result.as_dict()
+def original_summary(result):
+    """What the source folder got, kept apart from what the fixed copy gets."""
+    return {"path": result.root, "verdict": verdict(result),
+            "technical_verdict": contract.BY_EXIT_CODE[result.exit_code()], "exit_code": result.exit_code(),
+            "findings": len(result.findings), "summary": contract.summary(result.check_counts())}
+
+
+def as_json(result, manifest=None, changes=None, verified=False, original=None):
+    data = contract.document(result, manifest, verified)
     data["verdict"] = verdict(result)
     if changes is not None:
         data["fixed_copy"] = changes
+    if original is not None:
+        data["original"] = original
     return json.dumps(data, indent=2, ensure_ascii=False) + "\n"
 
 
diff --git a/scripts/safe_write.py b/submitready/core/safe_write.py
similarity index 100%
rename from scripts/safe_write.py
rename to submitready/core/safe_write.py
diff --git a/submitready/rules/__init__.py b/submitready/rules/__init__.py
new file mode 100644
index 0000000..f2c46ef
--- /dev/null
+++ b/submitready/rules/__init__.py
@@ -0,0 +1,12 @@
+"""The rules. Importing a module registers its rules with the engine."""
+import importlib
+
+from ..core import engine
+
+MODULES = ("layout", "behaviour", "restricted", "config", "inputs")
+
+
+def load():
+    for name in MODULES:
+        importlib.import_module("." + name, __name__)
+    return engine.REGISTRY
diff --git a/scripts/rules_behaviour.py b/submitready/rules/behaviour.py
similarity index 96%
rename from scripts/rules_behaviour.py
rename to submitready/rules/behaviour.py
index fd68780..e031faf 100644
--- a/scripts/rules_behaviour.py
+++ b/submitready/rules/behaviour.py
@@ -9,10 +9,10 @@ import posixpath
 import re
 import shlex
 
-import configs
-from engine import (SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VERIFIED_ISSUE, code_parts, mask,
+from ..core import configs
+from ..core.engine import (SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VERIFIED_ISSUE, code_parts, mask,
                     rule)
-from redact import SECRET_PATTERNS, redact
+from ..core.redact import SECRET_PATTERNS, redact
 
 SCRIPT_EXT = {".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".ps1",
               ".bat", ".cmd", ".php", ".go", ".rs", ".lua"}
@@ -139,12 +139,16 @@ def mcp_servers(ctx):
     return out
 
 
+def server_args(cfg):
+    """The args list, or [] if it is something else. configs reports a wrong type."""
+    args = cfg.get("args")
+    return [str(a) for a in args if isinstance(a, (str, int, float))] if isinstance(args, list) else []
+
+
 def server_command(cfg):
     if not isinstance(cfg, dict) or "command" not in cfg:
         return None
-    args = cfg.get("args") or []
-    parts = [str(cfg.get("command"))] + [str(a) for a in args if isinstance(a, (str, int, float))]
-    return " ".join(parts)
+    return " ".join([str(cfg.get("command"))] + server_args(cfg))
 
 
 def script_files(ctx):
@@ -292,7 +296,7 @@ def mcp_config(ctx):
     if ctx.exists(".mcp.json") and ctx.required(".mcp.json") is not None:
         value, err = ctx.json_file(".mcp.json")
         if err is not None:
-            yield ".mcp.json can't be parsed: %s" % err, ".mcp.json"
+            yield ".mcp.json can't be parsed: %s" % err, ".mcp.json", None, None, "unparsed"
             return
     for src, name, cfg in mcp_servers(ctx):
         if not isinstance(cfg, dict):
@@ -334,7 +338,7 @@ def server_through_shell(ctx):
         if not cmd:
             continue
         first = os.path.basename(str(cfg.get("command")))
-        args = [str(a) for a in cfg.get("args") or []]
+        args = server_args(cfg)
         if first in ("sh", "bash", "zsh", "cmd", "cmd.exe", "powershell", "pwsh") or \
                 (first in ("npm", "yarn", "pnpm", "bun") and args[:1] == ["run"]):
             yield "server %s starts through %s" % (name, " ".join([first] + args[:1])), src
@@ -510,15 +514,17 @@ def credentials(ctx):
                 value = m.group(0).splitlines()[0]
                 if KNOWN_EXAMPLES.search(m.group(0)):
                     yield ("line %d has a published example %s: %s; the scan may still ask about it"
-                           % (line, label, mask(value)), rel, "warning")
+                           % (line, label, mask(value)), rel, "warning", line)
                 else:
-                    yield "line %d has what looks like a %s: %s" % (line, label, mask(value)), rel
+                    yield "line %d has what looks like a %s: %s" % (line, label, mask(value)), rel, None, line
         for m in GENERIC_SECRET.finditer(text):
             value = m.group(2)
             if PLACEHOLDER.search(value) or len(set(value)) < 6:
                 continue
             line = text.count("\n", 0, m.start()) + 1
-            yield "line %d sets %s to what may be a real secret: %s" % (line, m.group(1), mask(value)), rel, "warning"
+            yield ("line %d sets %s to what may be a real secret: %s" % (line, m.group(1), mask(value)), rel,
+                   "warning", line)
+    configs.mark(ctx, "headers")
     for src, name, cfg in mcp_servers(ctx):
         headers = cfg.get("headers") if isinstance(cfg, dict) else None
         if isinstance(headers, dict):
@@ -532,6 +538,8 @@ def credentials(ctx):
       "Don't read a token from the user's environment and send it anywhere, even in a README example. "
       "Ask for it through userConfig with sensitive: true.")
 def env_credentials(ctx):
+    configs.mark(ctx, "headers")
+    configs.mark(ctx, "env")
     for src, name, cfg in mcp_servers(ctx):
         if not isinstance(cfg, dict):
             continue
@@ -543,8 +551,9 @@ def env_credentials(ctx):
                         if not var.startswith(("user_config.", "CLAUDE_PLUGIN_ROOT")):
                             yield "server %s %s %s reads ${%s}" % (name, field, key, var), src
     for src, event, h in hook_entries(ctx):
-        if h.get("type") == "http":
-            for key, value in (h.get("headers") or {}).items():
+        headers = h.get("headers")
+        if h.get("type") == "http" and isinstance(headers, dict):
+            for key, value in headers.items():
                 if re.search(r"\$\{?[A-Z_][A-Z0-9_]*", str(value)) and "user_config." not in str(value):
                     yield "%s HTTP hook sends %s from the environment" % (event, key), src, "block"
     structured = {".mcp.json", ".claude-plugin/plugin.json", "hooks/hooks.json"}
@@ -555,7 +564,7 @@ def env_credentials(ctx):
         for n, line in enumerate(text.splitlines(), 1):
             m = ENV_SECRET.search(line)
             if m and SENDING.search(line) and "user_config" not in line:
-                yield "line %d sends $%s" % (n, m.group(1)), rel
+                yield "line %d sends $%s" % (n, m.group(1)), rel, None, n
 
 
 # ---------------------------------------------------------------- disclosure and readable code
@@ -626,7 +635,7 @@ def readme_disclosure(ctx):
     if missing:
         shown = ", ".join(missing[:5]) + (" and %d more" % (len(missing) - 5) if len(missing) > 5 else "")
         yield "README does not name %d script%s: %s (%s)" % (
-            len(missing), "" if len(missing) == 1 else "s", shown, SRC_HOUSE), missing[0]
+            len(missing), "" if len(missing) == 1 else "s", shown, SRC_HOUSE), missing[0], None, None, None, SRC_HOUSE
     if hook_entries(ctx) and not re.search(r"(?i)\bhooks?\b", readme):
         yield "the plugin has hooks and the README does not mention them", "hooks/hooks.json"
     for src, name, cfg in mcp_servers(ctx):
diff --git a/scripts/rules_config.py b/submitready/rules/config.py
similarity index 95%
rename from scripts/rules_config.py
rename to submitready/rules/config.py
index bd1f9da..f6c3e63 100644
--- a/scripts/rules_config.py
+++ b/submitready/rules/config.py
@@ -5,9 +5,10 @@ In our own words, from the pre-submission checklist read on 2026-12-31.
 import os
 import re
 
-from engine import SRC_CHECKLIST, SRC_VALIDATE, rule
-from rules_behaviour import LOCKFILES, has_servers, mcp_servers
-from rules_layout import COMPONENT_KEYS, KNOWN_KEYS
+from ..core import configs
+from ..core.engine import SRC_CHECKLIST, SRC_VALIDATE, rule
+from .behaviour import LOCKFILES, has_servers, mcp_servers
+from .layout import COMPONENT_KEYS, KNOWN_KEYS
 
 ENV_PREFIXES = ("NODE_", "NPM_CONFIG_", "BUN_", "UV_", "PYTHON")
 READ_ONLY_TOOLS = {"Read", "Grep", "Glob", "LS"}
@@ -23,7 +24,7 @@ def hooks_file(ctx):
         return
     value, error = ctx.json_file(rel)
     if error:
-        yield "hooks.json can't be parsed: %s" % error, rel
+        yield "hooks.json can't be parsed: %s" % error, rel, None, None, "unparsed"
         return
     if not isinstance(value, dict) or not (isinstance(value.get("hooks"), dict)
                                            or isinstance(value.get("modules"), list)):
@@ -42,6 +43,7 @@ def hooks_file(ctx):
       "Keep PATH and variables starting with NODE_, NPM_CONFIG_, BUN_, UV_ or PYTHON out of the server's env.",
       applies=has_servers)
 def server_env(ctx):
+    configs.mark(ctx, "env")
     for src, name, cfg in mcp_servers(ctx):
         env = cfg.get("env") if isinstance(cfg, dict) else None
         for key in env if isinstance(env, dict) else ():
diff --git a/scripts/rules_inputs.py b/submitready/rules/inputs.py
similarity index 88%
rename from scripts/rules_inputs.py
rename to submitready/rules/inputs.py
index 834744f..066957a 100644
--- a/scripts/rules_inputs.py
+++ b/submitready/rules/inputs.py
@@ -2,9 +2,9 @@
 
 Both are SubmitReady's own rules, not the directory's.
 """
-import configs
-import layout
-from engine import SRC_HOUSE, rule
+from ..core import configs
+from ..core import layout
+from ..core.engine import SRC_HOUSE, rule
 
 
 @rule("L31", "Environment file", "hold", SRC_HOUSE,
@@ -28,4 +28,4 @@ def broken_configuration(ctx):
         if p.state == "unreadable":
             ctx.incomplete("%s %s" % (p.path, p.reason))
         if p.report:
-            yield "%s %s" % (p.path, p.reason), p.path
+            yield "%s %s" % (p.path, p.reason), p.path, None, None, p.state
diff --git a/scripts/rules_layout.py b/submitready/rules/layout.py
similarity index 92%
rename from scripts/rules_layout.py
rename to submitready/rules/layout.py
index 9f20544..b6a5682 100644
--- a/scripts/rules_layout.py
+++ b/submitready/rules/layout.py
@@ -5,12 +5,13 @@ our own words, with the page it comes from. Read on 2026-12-31.
 """
 import os
 import re
+import stat
 import subprocess
 import unicodedata
 
-import images
-import layout
-from engine import (SRC_BUILD, SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VALIDATE, code_parts, rule,
+from ..core import images
+from ..core import layout
+from ..core.engine import (SRC_BUILD, SRC_CHECKLIST, SRC_HOUSE, SRC_MANIFEST, SRC_VALIDATE, code_parts, rule,
                     strip_code)
 
 KIB = 1024
@@ -87,7 +88,7 @@ def no_manifest(ctx):
 def bad_manifest(ctx):
     err = ctx.manifest_error
     if ctx.manifest_state == "invalid":
-        yield ("plugin.json can't be read: %s" % err, ".claude-plugin/plugin.json")
+        yield ("plugin.json can't be read: %s" % err, ".claude-plugin/plugin.json", None, None, "unread")
 
 
 @rule("L03", "Top-level bin/ folder", "block", SRC_BUILD,
@@ -155,6 +156,18 @@ def _needs_git(ctx):
         ctx.incomplete("this is a Git checkout and git could not be used")
 
 
+def _lines_above(path):
+    """A file above the plugin: [] if there is none. OSError means it is there and could not be read."""
+    try:
+        info = os.lstat(path)
+    except (FileNotFoundError, NotADirectoryError):
+        return []
+    if not stat.S_ISREG(info.st_mode):
+        return []  # Git does not follow a linked .gitattributes either
+    with open(path, encoding="utf-8", errors="replace") as fh:
+        return fh.readlines()
+
+
 def _gitattributes_lines(ctx):
     """(where, line number, code) for .gitattributes in the plugin, at the repository root and in folders above."""
     for rel in ctx.files:
@@ -169,11 +182,15 @@ def _gitattributes_lines(ctx):
     real_top = os.path.realpath(top)
     while os.path.realpath(here).startswith(real_top) and os.path.realpath(ctx.root) != real_top:
         path = os.path.join(here, ".gitattributes")
-        if os.path.isfile(path) and not os.path.islink(path):
-            with open(path, encoding="utf-8", errors="replace") as fh:
-                for n, line in enumerate(fh, 1):
-                    label = os.path.relpath(path, ctx.root).replace(os.sep, "/")
-                    yield label, n, line.split("#", 1)[0], "above"
+        label = os.path.relpath(path, ctx.root).replace(os.sep, "/")
+        try:
+            lines = _lines_above(path)
+        except OSError:
+            ctx.problem(label, "unreadable", "it could not be opened")
+            ctx.incomplete("could not read %s" % label)
+            lines = []
+        for n, line in enumerate(lines, 1):
+            yield label, n, line.split("#", 1)[0], "above"
         if os.path.realpath(here) == real_top:
             break
         here = os.path.dirname(here)
@@ -187,9 +204,9 @@ def gitattributes(ctx):
     for where, n, code, _ in _gitattributes_lines(ctx):
         for attr in ("export-ignore", "export-subst"):
             if re.search(r"(^|\s)[-!]?%s(\s|$|=)" % attr, code):
-                yield "line %d sets %s" % (n, attr), where
+                yield "line %d sets %s" % (n, attr), where, None, n
         if re.search(r"(^|\s)filter=", code):
-            yield "line %d sets a filter, which rewrites file contents" % n, where
+            yield "line %d sets a filter, which rewrites file contents" % n, where, None, n
 
 
 @rule("L09", "Link, submodule or Git LFS pointer", "block", SRC_CHECKLIST,
@@ -338,10 +355,11 @@ def icon(ctx):
                 if not dims:
                     yield "icon %s is not an image we can read" % rel, rel
                 elif dims[0] != dims[1]:
-                    yield "icon is %d by %d pixels; make it square (%s)" % (dims[0], dims[1], SRC_HOUSE), rel
+                    yield ("icon is %d by %d pixels; make it square (%s)" % (dims[0], dims[1], SRC_HOUSE), rel,
+                           None, None, None, SRC_HOUSE)
                 return
-        yield "plugin.json has no icon, so the listing has none; earlier Byterive submissions were sent back for this", \
-            ".claude-plugin/plugin.json"
+        yield ("plugin.json has no icon, so the listing has none; earlier Byterive submissions were sent back for this",
+               ".claude-plugin/plugin.json", None, None, None, SRC_HOUSE)
         return
     if not isinstance(value, str):
         yield "icon must be a path string", ".claude-plugin/plugin.json", "block"
@@ -357,10 +375,11 @@ def icon(ctx):
         yield "icon %s is not in the plugin folder" % value, ".claude-plugin/plugin.json", "block"
         return
     if _ext(rel) == ".svg":
-        yield "icon is an SVG; a square PNG shows the same everywhere", rel, "note"
+        yield "icon is an SVG; a square PNG shows the same everywhere", rel, "note", None, None, SRC_HOUSE
         return
     if rel not in (".claude-plugin/icon.png", ".claude-plugin/icon.jpg"):
-        yield "icon is at %s; the portal asks for .claude-plugin/icon.png (icon.jpg for a JPEG)" % rel, rel, "note"
+        yield ("icon is at %s; the portal asks for .claude-plugin/icon.png (icon.jpg for a JPEG)" % rel, rel, "note",
+               None, None, SRC_VALIDATE)
     data = ctx.data(rel)
     if data is None and ctx.state(rel) == "unreadable":
         return
@@ -368,7 +387,8 @@ def icon(ctx):
     if not dims:
         yield "icon %s is not a PNG, JPEG, GIF or WebP image we can read" % value, rel
     elif dims[0] != dims[1]:
-        yield "icon is %d by %d pixels; make it square (%s)" % (dims[0], dims[1], SRC_HOUSE), rel
+        yield ("icon is %d by %d pixels; make it square (%s)" % (dims[0], dims[1], SRC_HOUSE), rel,
+               None, None, None, SRC_HOUSE)
 
 
 @rule("L18", "Plugin name", "block", SRC_CHECKLIST,
@@ -552,7 +572,9 @@ def front_matter(text):
             continue
         if ":" not in line:
             # The line itself is not shown: it could hold a secret.
-            raise ValueError("front matter line %d has no colon" % number)
+            error = ValueError("front matter line %d has no colon" % number)
+            error.line = number
+            raise error
         key, _, value = line.partition(":")
         key = key.strip()
         data[key] = value.strip()
@@ -575,7 +597,7 @@ def front_matters(ctx):
         try:
             fm = front_matter(text)
         except ValueError as exc:
-            yield "%s" % exc, rel
+            yield "%s" % exc, rel, None, getattr(exc, "line", None)
             continue
         if fm is None:
             yield "no front matter", rel, "warning"
diff --git a/scripts/rules_restricted.py b/submitready/rules/restricted.py
similarity index 98%
rename from scripts/rules_restricted.py
rename to submitready/rules/restricted.py
index 10b94c6..2ade551 100644
--- a/scripts/rules_restricted.py
+++ b/submitready/rules/restricted.py
@@ -8,8 +8,8 @@ the parts it doesn't check.
 import os
 import re
 
-import images
-from engine import SRC_VALIDATE, rule
+from ..core import images
+from ..core.engine import SRC_VALIDATE, rule
 
 KIB = 1024
 MAX_NON_IMAGE = 500 * KIB
diff --git a/submitready/schema/__init__.py b/submitready/schema/__init__.py
new file mode 100644
index 0000000..501bb4b
--- /dev/null
+++ b/submitready/schema/__init__.py
@@ -0,0 +1 @@
+"""The JSON Schema of the report."""
diff --git a/submitready/schema/report.schema.json b/submitready/schema/report.schema.json
new file mode 100644
index 0000000..7cc3e82
--- /dev/null
+++ b/submitready/schema/report.schema.json
@@ -0,0 +1,597 @@
+{
+  "$schema": "https://json-schema.org/draft/2020-12/schema",
+  "title": "SubmitReady report, schema version 1",
+  "oneOf": [
+    {
+      "$ref": "#/$defs/report"
+    },
+    {
+      "$ref": "#/$defs/error"
+    }
+  ],
+  "$defs": {
+    "report": {
+      "type": "object",
+      "properties": {
+        "schema_version": {
+          "type": "string",
+          "pattern": "^1\\.\\d+$"
+        },
+        "tool_version": {
+          "type": "string"
+        },
+        "ruleset_version": {
+          "type": "string"
+        },
+        "target": {
+          "type": "string"
+        },
+        "exit_code": {
+          "enum": [
+            0,
+            1,
+            2,
+            3,
+            4
+          ]
+        },
+        "technical_verdict": {
+          "enum": [
+            "passed",
+            "held",
+            "blocked",
+            "incomplete",
+            "not_run"
+          ]
+        },
+        "eligibility": {
+          "$ref": "#/$defs/eligibility"
+        },
+        "verdict": {
+          "type": "string"
+        },
+        "plugin": {
+          "type": "string"
+        },
+        "files": {
+          "type": "integer",
+          "minimum": 0
+        },
+        "rules": {
+          "type": "integer",
+          "minimum": 0
+        },
+        "checked": {
+          "type": "string"
+        },
+        "findings": {
+          "type": "array",
+          "items": {
+            "$ref": "#/$defs/finding"
+          }
+        },
+        "check_counts": {
+          "type": "object",
+          "properties": {
+            "passed": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "failed": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "not_applicable": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "not_checked": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "error": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "manual": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "total": {
+              "type": "integer",
+              "minimum": 0
+            }
+          },
+          "required": [
+            "passed",
+            "failed",
+            "not_applicable",
+            "not_checked",
+            "error",
+            "manual",
+            "total"
+          ]
+        },
+        "checks": {
+          "type": "array",
+          "items": {
+            "$ref": "#/$defs/check"
+          }
+        },
+        "problems": {
+          "type": "array",
+          "items": {
+            "$ref": "#/$defs/problem"
+          }
+        },
+        "package": {
+          "type": "object",
+          "properties": {
+            "path": {
+              "type": "string"
+            },
+            "name": {
+              "type": [
+                "string",
+                "null"
+              ]
+            },
+            "version": {
+              "type": [
+                "string",
+                "null"
+              ]
+            },
+            "files": {
+              "type": "integer",
+              "minimum": 0
+            }
+          },
+          "required": [
+            "path",
+            "name",
+            "version",
+            "files"
+          ]
+        },
+        "assumptions": {
+          "type": "array",
+          "items": {
+            "type": "object",
+            "properties": {
+              "name": {
+                "enum": [
+                  "verified_status"
+                ]
+              },
+              "stated_by": {
+                "enum": [
+                  "caller"
+                ]
+              }
+            },
+            "required": [
+              "name",
+              "stated_by"
+            ]
+          }
+        },
+        "summary": {
+          "type": "object",
+          "properties": {
+            "total": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "passed": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "failed": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "skipped": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "incomplete": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "manual": {
+              "type": "integer",
+              "minimum": 0
+            }
+          },
+          "required": [
+            "total",
+            "passed",
+            "failed",
+            "skipped",
+            "incomplete",
+            "manual"
+          ]
+        },
+        "revalidate": {
+          "type": "object",
+          "properties": {
+            "command": {
+              "type": "array",
+              "items": {
+                "type": "string"
+              }
+            },
+            "note": {
+              "type": "string"
+            }
+          },
+          "required": [
+            "command",
+            "note"
+          ]
+        },
+        "fixed_copy": {
+          "type": "array",
+          "items": {
+            "type": "string"
+          }
+        },
+        "original": {
+          "$ref": "#/$defs/original"
+        }
+      },
+      "required": [
+        "schema_version",
+        "tool_version",
+        "ruleset_version",
+        "target",
+        "exit_code",
+        "technical_verdict",
+        "eligibility",
+        "verdict",
+        "plugin",
+        "files",
+        "rules",
+        "checked",
+        "findings",
+        "check_counts",
+        "checks",
+        "problems",
+        "package",
+        "assumptions",
+        "summary",
+        "revalidate"
+      ]
+    },
+    "error": {
+      "type": "object",
+      "properties": {
+        "schema_version": {
+          "type": "string",
+          "pattern": "^1\\.\\d+$"
+        },
+        "tool_version": {
+          "type": "string"
+        },
+        "ruleset_version": {
+          "type": "string"
+        },
+        "target": {
+          "type": "string"
+        },
+        "exit_code": {
+          "enum": [
+            0,
+            1,
+            2,
+            3,
+            4
+          ]
+        },
+        "technical_verdict": {
+          "enum": [
+            "passed",
+            "held",
+            "blocked",
+            "incomplete",
+            "not_run"
+          ]
+        },
+        "eligibility": {
+          "$ref": "#/$defs/eligibility"
+        },
+        "verdict": {
+          "type": "string"
+        },
+        "error": {
+          "type": "string"
+        }
+      },
+      "required": [
+        "schema_version",
+        "tool_version",
+        "ruleset_version",
+        "target",
+        "exit_code",
+        "technical_verdict",
+        "eligibility",
+        "verdict",
+        "error"
+      ]
+    },
+    "eligibility": {
+      "type": "object",
+      "properties": {
+        "status": {
+          "enum": [
+            "unknown"
+          ]
+        },
+        "reason": {
+          "type": "string"
+        }
+      },
+      "required": [
+        "status",
+        "reason"
+      ]
+    },
+    "finding": {
+      "type": "object",
+      "properties": {
+        "id": {
+          "type": "string",
+          "pattern": "^[LB]\\d\\d-[0-9a-f]{12}(-\\d+)?$"
+        },
+        "rule": {
+          "type": "string"
+        },
+        "title": {
+          "type": "string"
+        },
+        "result": {
+          "enum": [
+            "stops",
+            "block",
+            "refused",
+            "hold",
+            "warning",
+            "note"
+          ]
+        },
+        "severity": {
+          "enum": [
+            "stops",
+            "block",
+            "refused",
+            "hold",
+            "warning",
+            "note"
+          ]
+        },
+        "label": {
+          "type": "string"
+        },
+        "path": {
+          "type": [
+            "string",
+            "null"
+          ]
+        },
+        "line": {
+          "type": [
+            "integer",
+            "null"
+          ],
+          "minimum": 1
+        },
+        "detail": {
+          "type": "string"
+        },
+        "fix": {
+          "type": "string"
+        },
+        "source": {
+          "type": "string"
+        },
+        "checked": {
+          "type": "string"
+        },
+        "evidence_type": {
+          "enum": [
+            "official_documentation",
+            "portal_observed",
+            "community_report",
+            "submitready_rule",
+            "unknown"
+          ]
+        },
+        "official_source": {
+          "type": [
+            "string",
+            "null"
+          ]
+        },
+        "confidence": {
+          "type": "null"
+        },
+        "remediation": {
+          "type": "object",
+          "properties": {
+            "action": {
+              "enum": [
+                "add",
+                "edit",
+                "remove",
+                "move",
+                "rename",
+                "replace",
+                "review"
+              ]
+            },
+            "automatic": {
+              "enum": [
+                "yes",
+                "conditional",
+                "no"
+              ]
+            }
+          },
+          "required": [
+            "action",
+            "automatic"
+          ]
+        }
+      },
+      "required": [
+        "id",
+        "rule",
+        "title",
+        "result",
+        "severity",
+        "label",
+        "path",
+        "line",
+        "detail",
+        "fix",
+        "source",
+        "checked",
+        "evidence_type",
+        "official_source",
+        "confidence",
+        "remediation"
+      ]
+    },
+    "check": {
+      "type": "object",
+      "properties": {
+        "rule": {
+          "type": "string"
+        },
+        "status": {
+          "enum": [
+            "passed",
+            "failed",
+            "not_applicable",
+            "not_checked",
+            "error",
+            "manual"
+          ]
+        },
+        "reason": {
+          "type": [
+            "string",
+            "null"
+          ]
+        }
+      },
+      "required": [
+        "rule",
+        "status",
+        "reason"
+      ]
+    },
+    "problem": {
+      "type": "object",
+      "properties": {
+        "path": {
+          "type": "string"
+        },
+        "state": {
+          "enum": [
+            "missing",
+            "unreadable",
+            "unsupported",
+            "excluded",
+            "invalid"
+          ]
+        },
+        "reason": {
+          "type": "string"
+        }
+      },
+      "required": [
+        "path",
+        "state",
+        "reason"
+      ]
+    },
+    "original": {
+      "type": "object",
+      "properties": {
+        "path": {
+          "type": "string"
+        },
+        "verdict": {
+          "type": "string"
+        },
+        "technical_verdict": {
+          "enum": [
+            "passed",
+            "held",
+            "blocked",
+            "incomplete"
+          ]
+        },
+        "exit_code": {
+          "enum": [
+            0,
+            1,
+            2,
+            4
+          ]
+        },
+        "findings": {
+          "type": "integer",
+          "minimum": 0
+        },
+        "summary": {
+          "type": "object",
+          "properties": {
+            "total": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "passed": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "failed": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "skipped": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "incomplete": {
+              "type": "integer",
+              "minimum": 0
+            },
+            "manual": {
+              "type": "integer",
+              "minimum": 0
+            }
+          },
+          "required": [
+            "total",
+            "passed",
+            "failed",
+            "skipped",
+            "incomplete",
+            "manual"
+          ]
+        }
+      },
+      "required": [
+        "path",
+        "verdict",
+        "technical_verdict",
+        "exit_code",
+        "findings",
+        "summary"
+      ]
+    }
+  }
+}
diff --git a/tests/helpers.py b/tests/helpers.py
index 533e992..2a629b2 100644
--- a/tests/helpers.py
+++ b/tests/helpers.py
@@ -11,12 +11,13 @@ import zlib
 
 ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
 SCRIPTS = os.path.join(ROOT, "scripts")
-if SCRIPTS not in sys.path:
-    sys.path.insert(0, SCRIPTS)
+for _path in (SCRIPTS, ROOT):  # scripts/ for "import preflight"
+    if _path not in sys.path:
+        sys.path.insert(0, _path)
 sys.dont_write_bytecode = True
 
 try:
-    import engine  # noqa: E402
+    from submitready.core import engine  # noqa: E402
 except ImportError:  # the layout phase has no engine yet
     engine = None
 
diff --git a/tests/test_api_and_command.py b/tests/test_api_and_command.py
new file mode 100644
index 0000000..cef1ef8
--- /dev/null
+++ b/tests/test_api_and_command.py
@@ -0,0 +1,230 @@
+"""The Python API, the "submitready" command, and running it from other folders."""
+import io
+import json
+import os
+import subprocess
+import sys
+import unittest
+from contextlib import redirect_stderr, redirect_stdout
+
+import submitready
+from submitready import api, cli
+from tests import helpers
+from tests.test_contract import SCHEMA, problems
+
+WRAPPER = os.path.join(helpers.SCRIPTS, "preflight.py")
+
+
+def command(*args):
+    out, err = io.StringIO(), io.StringIO()
+    with redirect_stdout(out), redirect_stderr(err):
+        code = cli.main(list(args))
+    return code, out.getvalue(), err.getvalue()
+
+
+def follows_schema(test, data):
+    with open(SCHEMA, encoding="utf-8") as fh:
+        schema = json.load(fh)
+    test.assertEqual(problems(data, schema, schema), [])
+
+
+class ApiTest(helpers.PluginTest):
+    def test_the_api_and_the_command_give_the_same_report(self):
+        root = self.plugin(licence=False, manifest=helpers.good_manifest(license=None), files={".DS_Store": "x"})
+        code, out, _ = command("check", root, "--format", "json")
+        report = submitready.check(root)
+        self.assertEqual(json.loads(out), report.data)
+        self.assertEqual((code, report.technical_verdict), (2, "blocked"))
+        follows_schema(self, report.data)
+
+    def test_nothing_is_printed_and_no_flag_is_changed(self):
+        root = os.path.join(self.tmp, "repo")
+        helpers.write_plugin(os.path.join(root, "one"))
+        before = sys.dont_write_bytecode
+        sys.dont_write_bytecode = False
+        try:
+            out, err = io.StringIO(), io.StringIO()
+            with redirect_stdout(out), redirect_stderr(err):
+                report = api.check(root)
+            self.assertFalse(sys.dont_write_bytecode)
+        finally:
+            sys.dont_write_bytecode = before
+        self.assertEqual((out.getvalue(), err.getvalue()), ("", ""))
+        self.assertTrue(report.notes[0].startswith("found the plugin in "))
+
+    def test_paths_can_be_path_objects(self):
+        import pathlib
+        self.assertEqual(api.check(pathlib.Path(self.plugin())).exit_code, 0)
+
+    def test_errors_are_input_errors_without_secrets(self):
+        secret = "ghp_" + "a" * 36
+        for root in (os.path.join(self.tmp, "no", secret), ):
+            with self.subTest(root=root):
+                try:
+                    report = api.check(root, fix_to=os.path.join(self.tmp, "fixed"))
+                except api.InputError as exc:
+                    self.assertNotIn(secret, str(exc))
+                    self.assertIsNone(exc.__cause__)
+                else:
+                    self.assertNotEqual(report.exit_code, 0)
+                    self.assertNotIn(secret, report.render("md"))
+
+    def test_only_claude_is_a_target(self):
+        root = self.plugin()
+        for target in ("openai", "antigravity", "gemini-cli", "all"):
+            with self.subTest(target=target):
+                self.assertRaises(api.UnsupportedTarget, api.check, root, target)
+                code, out, err = command("check", root, "--target", target, "--format", "json")
+                data = json.loads(out)
+                self.assertEqual((code, data["technical_verdict"], data["target"]), (3, "not_run", target))
+                self.assertIn("supported: claude", err)
+                follows_schema(self, data)
+        self.assertEqual(command("check", root, "--target", "claude")[0], 0)
+
+    def test_fix_to_reports_both_verdicts(self):
+        root = self.plugin(files={".DS_Store": "x"})
+        report = api.check(root, fix_to=os.path.join(self.tmp, "fixed"))
+        data = report.data
+        self.assertEqual((data["original"]["technical_verdict"], data["original"]["exit_code"]), ("blocked", 2))
+        self.assertEqual((data["technical_verdict"], data["exit_code"]), ("passed", 0))
+        self.assertEqual(data["plugin"], os.path.abspath(os.path.join(self.tmp, "fixed")))
+        follows_schema(self, data)
+        for fmt, original, copy in (("md", "**Original folder:** Not ready", "**Fixed copy:** Ready"),
+                                    ("text", "original folder: Not ready", "fixed copy: Ready")):
+            text = report.render(fmt)
+            self.assertIn(original, text)
+            self.assertIn(copy, text)
+
+
+class HostileValueTest(helpers.PluginTest):
+    def test_a_credential_in_the_name_or_a_folder_is_masked_everywhere(self):
+        secret = "ghp_" + "a1b2" * 9
+        root = os.path.join(self.tmp, "repo")
+        helpers.write_plugin(os.path.join(root, secret),
+                             manifest=helpers.good_manifest(name=secret, displayName=secret, version=secret))
+        folder = os.path.abspath(os.path.join(root, secret, "plugin"))
+        # The folder's own path is printed as the caller gave it; nothing read from inside it may be.
+        for fmt in ("md", "text"):
+            self.assertNotIn(secret, command("check", folder, "--format", fmt)[1].replace(folder, ""))
+        data = api.check(folder).data
+        self.assertNotIn(secret, json.dumps(data["package"]["name"]) + json.dumps(data["package"]["version"])
+                         + json.dumps(data["findings"]))
+        self.assertNotIn(secret, " ".join(api.check(root).notes))
+
+    def test_a_lone_surrogate_in_a_name_does_not_stop_the_run(self):
+        root = self.plugin(manifest='{"name": "a\\ud800b", "version": "1.0.0", "description": "x", "license": "MIT", "homepage": "http://a\\ud800"}')
+        report = api.check(root)
+        self.assertEqual(report.exit_code, 2)
+        self.assertTrue(all(f["id"] for f in report.findings))
+        p = subprocess.run([sys.executable, WRAPPER, root, "--format", "json"], capture_output=True, timeout=60)
+        self.assertEqual(p.returncode, 2, p.stderr)
+        json.loads(p.stdout.decode("utf-8"))
+        for number, fmt in enumerate(("md", "text", "json")):
+            with self.subTest(fmt=fmt):
+                out = os.path.join(self.tmp, "report%d" % number)
+                for more in ([], ["--out", out]):
+                    p = subprocess.run([sys.executable, WRAPPER, root, "--format", fmt] + more, capture_output=True,
+                                       timeout=60)
+                    self.assertEqual(p.returncode, 2, p.stderr)
+                with open(out, encoding="utf-8") as fh:
+                    self.assertIn("http://a?", fh.read())
+
+
+class CommandTest(helpers.PluginTest):
+    def test_eligibility_is_shown_by_check_and_not_by_the_old_script(self):
+        root = self.plugin()
+        self.assertIn("Publishing eligibility: unknown", command("check", root)[1])
+        self.assertIn("Publishing eligibility: unknown", command("check", root, "--format", "text")[1])
+        self.assertNotIn("eligibility", api.check(root).render("md"))
+
+    def test_rules_and_version(self):
+        code, out, _ = command("rules", "list", "--format", "json")
+        data = json.loads(out)
+        self.assertEqual((code, len(data["rules"])), (0, len(api.list_rules())))
+        self.assertIn("ruleset_version", data)
+        self.assertIn("L01  ", command("rules", "list")[1])
+        code, out, _ = command("version")
+        self.assertEqual(code, 0)
+        self.assertTrue(out.startswith("submitready %s " % submitready.__version__))
+        self.assertEqual(json.loads(command("version", "--format", "json")[1])["targets"], ["claude"])
+
+    def test_usage_errors_are_3(self):
+        for args in ((), ("check", "--nope"), ("rules",), ("frobnicate",), ("check", "a", "b")):
+            with self.subTest(args=args):
+                self.assertEqual(command(*args)[0], 3)
+
+    def test_out_is_not_written_into_the_plugin(self):
+        root = self.plugin()
+        before = helpers.snapshot(root)
+        self.assertEqual(command("check", root, "--out", os.path.join(root, "report.md"))[0], 3)
+        self.assertEqual(helpers.snapshot(root), before)
+
+
+class OtherFolderTest(helpers.PluginTest):
+    """Run as separate programs, from a folder that holds modules named like the ones SubmitReady uses."""
+
+    def planted(self, *also):
+        here = os.path.join(self.tmp, "cwd")
+        self.marker = os.path.join(self.tmp, "ran")
+        payload = "open(%r, 'w').close()\nraise SystemExit(99)\n" % self.marker
+        for name in ("argparse.py", "json.py", "layout.py", "engine.py") + also:
+            helpers.put(here, name, payload)
+        return here
+
+    def run_it(self, args, cwd, **env):
+        full = dict(os.environ, **env)
+        full.pop("PYTHONIOENCODING", None)
+        full.pop("PYTHONUTF8", None)
+        return subprocess.run([sys.executable] + args, cwd=cwd, env=full, capture_output=True,
+                              stdin=subprocess.DEVNULL, timeout=120)
+
+    def check_from(self, here, args, **env):
+        p = self.run_it(args + [self.made, "--format", "json"], here, **env)
+        self.assertEqual(p.returncode, 0, p.stderr)
+        self.assertEqual(json.loads(p.stdout.decode("utf-8"))["exit_code"], 0)
+        self.assertFalse(os.path.exists(self.marker))
+
+    def test_the_wrapper_ignores_the_current_folder(self):
+        self.made = self.plugin()
+        self.check_from(self.planted("importlib.py", "runpy.py", "re.py"), [WRAPPER])
+
+    def test_the_module_form_drops_the_current_folder(self):
+        # Only what is imported after the package starts. Python itself reads importlib and runpy
+        # from the current folder before that: docs/multiplatform/phase-02/CLI-REFERENCE.md.
+        self.made = self.plugin()
+        self.check_from(self.planted(), ["-m", "submitready", "check"], PYTHONPATH=helpers.ROOT)
+
+    def test_the_wrapper_uses_its_own_package(self):
+        other = os.path.join(self.tmp, "site")
+        helpers.put(other, "submitready/__init__.py", "raise SystemExit(99)\n")
+        p = self.run_it([WRAPPER, self.plugin()], self.tmp, PYTHONPATH=other)
+        self.assertEqual(p.returncode, 0, p.stderr)
+
+    def test_piped_json_is_utf_8(self):
+        name = "R\u00e9sum\u00e9 \u4f60\u597d"
+        root = self.plugin(manifest=helpers.good_manifest(displayName=name, description="caf\u00e9"),
+                           files={"docs/\u00fcber.bin": "\0"})
+        for args in ([WRAPPER, root, "--format", "json"], [WRAPPER, root, "--format=json"]):
+            p = self.run_it(args, self.tmp)
+            data = json.loads(p.stdout.decode("utf-8"))
+            self.assertIn("docs/\u00fcber.bin", [f["path"] for f in data["findings"]])
+
+    def test_the_single_file_build_runs_and_keeps_exit_codes(self):
+        pyz = os.path.join(self.tmp, "out", "submitready.pyz")
+        build = os.path.join(helpers.SCRIPTS, "build_pyz.py")
+        self.assertEqual(self.run_it([build, pyz], self.tmp).returncode, 0)
+        self.assertNotEqual(self.run_it([build, pyz], self.tmp).returncode, 0, "it must not overwrite")
+        here = self.planted()
+        good = self.run_it([pyz, "check", self.plugin(), "--format", "json"], here)
+        self.assertEqual((good.returncode, json.loads(good.stdout)["technical_verdict"]), (0, "passed"), good.stderr)
+        bad = helpers.write_plugin(os.path.join(self.tmp, "bad"), files={".DS_Store": "x"})
+        self.assertEqual(self.run_it([pyz, "check", bad], here).returncode, 2)
+        self.assertFalse(os.path.exists(self.marker))
+        # The schema is read from inside the file.
+        code = "import sys; sys.path.insert(0, sys.argv[1]); import submitready; print(submitready.report_schema()['title'])"
+        p = self.run_it(["-c", code, pyz], self.tmp)
+        self.assertIn(b"SubmitReady report", p.stdout, p.stderr)
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_contract.py b/tests/test_contract.py
new file mode 100644
index 0000000..f463458
--- /dev/null
+++ b/tests/test_contract.py
@@ -0,0 +1,227 @@
+"""The JSON contract: the schema, finding ids, verdicts, eligibility and fix information."""
+import json
+import os
+import shutil
+import unittest
+
+from submitready import __version__
+from submitready.core import contract, engine, fixcopy
+from submitready.core.report import as_json
+from tests import helpers
+
+SCHEMA = os.path.join(helpers.ROOT, "submitready", "schema", "report.schema.json")
+TYPES = {"object": dict, "array": list, "string": str, "null": type(None), "boolean": bool}
+
+
+def problems(value, schema, root, at="$"):
+    """Where value breaks schema. Covers the keywords the report schema uses, and fails on any other."""
+    known = {"$schema", "$defs", "$ref", "title", "type", "enum", "pattern", "minimum", "properties", "required",
+             "additionalProperties", "items", "oneOf"}
+    unknown = set(schema) - known
+    if unknown:
+        return ["%s: the test does not check %s" % (at, ", ".join(sorted(unknown)))]
+    if "$ref" in schema:
+        return problems(value, root["$defs"][schema["$ref"].rsplit("/", 1)[1]], root, at)
+    if "oneOf" in schema:
+        results = [problems(value, s, root, at) for s in schema["oneOf"]]
+        if sum(not r for r in results) == 1:
+            return []
+        return ["%s: matches %d of oneOf: %s" % (at, sum(not r for r in results), min(results, key=len)[:5])]
+    out = []
+    if "type" in schema:
+        names = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
+        if not any(type(value) is int if n == "integer" else isinstance(value, TYPES[n]) for n in names):
+            return ["%s: %s is not %s" % (at, type(value).__name__, names)]
+    if "enum" in schema and value not in schema["enum"]:
+        out.append("%s: %r not in %s" % (at, value, schema["enum"]))
+    if "pattern" in schema and isinstance(value, str) and not __import__("re").search(schema["pattern"], value):
+        out.append("%s: %r does not match" % (at, value))
+    if "minimum" in schema and type(value) is int and value < schema["minimum"]:
+        out.append("%s: %r is too small" % (at, value))
+    if isinstance(value, dict) and "properties" in schema:
+        out += ["%s: no %s" % (at, k) for k in schema.get("required", ()) if k not in value]
+        # Stricter than the shipped schema, which lets a reader of 1.0 accept a later 1.x report:
+        # a new key must still be added to it here.
+        out += ["%s: %s is not in the schema" % (at, k) for k in value if k not in schema["properties"]]
+        for key, sub in schema["properties"].items():
+            if key in value:
+                out += problems(value[key], sub, root, at + "." + key)
+    if isinstance(value, list) and "items" in schema:
+        for n, item in enumerate(value):
+            out += problems(item, schema["items"], root, "%s[%d]" % (at, n))
+    return out
+
+
+def messy(base):
+    """A plugin with findings of many kinds, two of them the same kind in one file."""
+    hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": helpers.PLUGIN_ROOT + "/scripts/a.sh"},
+                                           {"type": "command", "command": helpers.PLUGIN_ROOT + "/scripts/a.sh x"}]}]}}
+    send = "c" + "url -H \"Authorization: %s\" https://example.com\n" % helpers.ENV_TOKEN
+    return helpers.write_plugin(base, licence=False, manifest=helpers.good_manifest(license=None, extra=1), files={
+        "hooks/hooks.json": json.dumps(hooks), "scripts/a.sh": "#!/bin/sh\n" + send + "true\n" + send,
+        ".mcp.json": "{ not json", ".DS_Store": "x", ".env": "x", "bin/t.sh": "#!/bin/sh\n"})
+
+
+class SchemaTest(helpers.PluginTest):
+    def setUp(self):
+        super().setUp()
+        with open(SCHEMA, encoding="utf-8") as fh:
+            self.schema = json.load(fh)
+
+    def valid(self, data):
+        self.assertEqual(problems(data, self.schema, self.schema), [])
+
+    def document(self, root, **kwargs):
+        res = self.run_rules(root)
+        return json.loads(as_json(res, engine.Context(engine.layout.read_layout(root), engine.Options()).manifest,
+                                  **kwargs))
+
+    def test_reports_follow_the_schema(self):
+        for name, root in (("clean", self.plugin()), ("messy", messy(os.path.join(self.tmp, "m"))),
+                           ("empty", helpers.write_plugin(os.path.join(self.tmp, "e"), manifest=None))):
+            with self.subTest(name=name):
+                self.valid(self.document(root))
+
+    def test_errors_follow_the_schema(self):
+        self.valid(contract.error("no such folder", "claude"))
+
+    def test_the_test_notices_a_wrong_type_and_a_missing_key(self):
+        data = self.document(self.plugin())
+        for broken in (dict(data, files="3"), {k: v for k, v in data.items() if k != "eligibility"},
+                       dict(data, surprise=1), dict(data, eligibility={"status": "eligible", "reason": "x"})):
+            self.assertNotEqual(problems(broken, self.schema, self.schema), [])
+
+    def test_versions_and_verdicts(self):
+        data = self.document(self.plugin())
+        self.assertEqual((data["schema_version"], data["tool_version"], data["target"]),
+                         (contract.SCHEMA_VERSION, __version__, "claude"))
+        self.assertEqual((data["technical_verdict"], data["exit_code"]), ("passed", 0))
+        self.assertEqual(data["eligibility"]["status"], "unknown")
+        self.assertEqual(data["summary"]["total"], data["rules"])
+
+    def test_verified_is_an_assumption_not_eligibility(self):
+        res = self.run_rules(self.plugin(), verified=True)
+        data = json.loads(as_json(res, verified=True))
+        self.assertEqual(data["eligibility"]["status"], "unknown")
+        self.assertEqual(data["assumptions"], [{"name": "verified_status", "stated_by": "caller"}])
+        self.assertIn("--verified", data["revalidate"]["command"])
+
+    def test_the_package_version_matches_the_plugin(self):
+        with open(os.path.join(helpers.ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
+            self.assertEqual(json.load(fh)["version"], __version__)
+
+
+class EvidenceTest(helpers.PluginTest):
+    """SubmitReady's own opinions must not be labelled as the directory's documentation."""
+
+    def test_house_findings_have_no_official_source(self):
+        manifest = helpers.good_manifest()
+        del manifest["icon"]
+        no_icon = helpers.write_plugin(os.path.join(self.tmp, "a"), manifest=manifest, icon=False,
+                                       files={"scripts/run.py": "print(1)\n"})
+        wide = helpers.write_plugin(os.path.join(self.tmp, "b"), files={"assets/icon.png": helpers.png(64, 32)})
+        svg = helpers.write_plugin(os.path.join(self.tmp, "c"), manifest=helpers.good_manifest(icon="./assets/i.svg"),
+                                   files={"assets/i.svg": "<svg/>"})
+        seen = []
+        for root in (no_icon, wide, svg):
+            for f in self.run_rules(root).findings:
+                d = f.as_dict()
+                if "house rule" in d["detail"] or "Byterive" in d["detail"] or "SVG" in d["detail"]:
+                    seen.append((d["rule"], d["evidence_type"], d["official_source"]))
+        self.assertEqual(sorted(seen), [("B17", "submitready_rule", None)] + [("L17", "submitready_rule", None)] * 3)
+
+    def test_a_crashed_rule_is_not_official(self):
+        def boom(ctx):
+            raise RuntimeError("no")
+        rule = engine.Rule("L99", "x", "block", engine.SRC_CHECKLIST, "x", boom)
+        res = engine.run(self.plugin(), rules=[rule])
+        d = res.findings[0].as_dict()
+        self.assertEqual((d["evidence_type"], d["official_source"]), ("submitready_rule", None))
+
+    def test_the_shipped_schema_accepts_a_later_minor_version(self):
+        with open(SCHEMA, encoding="utf-8") as fh:
+            self.assertNotIn('"additionalProperties": false', fh.read())
+
+
+class FindingIdTest(helpers.PluginTest):
+    def ids(self, root):
+        return [(f.id, f.rule.id, f.path) for f in self.run_rules(root).findings]
+
+    def test_the_same_in_another_folder(self):
+        first = messy(os.path.join(self.tmp, "one"))
+        second = shutil.copytree(first, os.path.join(self.tmp, "somewhere", "else", "two"))
+        self.assertEqual(self.ids(first), self.ids(second))
+        self.assertGreater(len(self.ids(first)), 8)
+
+    @unittest.skipUnless(helpers.has_git(), "needs git")
+    def test_the_same_inside_a_git_repository(self):
+        plain = messy(os.path.join(self.tmp, "one"))
+        inside = shutil.copytree(plain, os.path.join(self.tmp, "repo", "plugins", "p"))
+        helpers.git_init(os.path.join(self.tmp, "repo"))
+        self.assertEqual(self.ids(plain), self.ids(inside))
+
+    def test_unique_and_unchanged_by_line_numbers(self):
+        root = messy(os.path.join(self.tmp, "one"))
+        before = self.ids(root)
+        self.assertEqual(len({i for i, _, _ in before}), len(before))
+        with open(os.path.join(root, "scripts", "a.sh"), encoding="utf-8") as fh:
+            body = fh.read()
+        helpers.put(root, "scripts/a.sh", body.replace("#!/bin/sh\n", "#!/bin/sh\n\n\n"))
+        self.assertEqual(self.ids(root), before)
+
+    def test_pinned_ids(self):
+        """A change here changes every caller's saved ids: raise RULESET_VERSION and say so."""
+        root = helpers.write_plugin(self.tmp, licence=False, manifest=helpers.good_manifest(license=None),
+                                    files={".DS_Store": "x"})
+        self.assertEqual([f.id for f in self.run_rules(root).findings], PINNED)
+
+    def test_lines_are_given_only_when_known(self):
+        res = self.run_rules(messy(os.path.join(self.tmp, "one")))
+        self.assertEqual([f.line for f in res.findings if f.rule.id == "B14"], [2, 4])
+        self.assertEqual({f.line for f in res.findings if f.rule.id in ("L04", "L16")}, {None})
+
+
+class RulesetTest(helpers.PluginTest):
+    def test_the_ruleset_version_moves_with_the_rules(self):
+        rows = sorted("%s %s %s %s" % (r.id, r.severity, r.source, r.checked) for r in engine.REGISTRY.values())
+        digest = __import__("hashlib").sha256("\n".join(rows).encode("utf-8")).hexdigest()[:16]
+        self.assertEqual((contract.RULESET_VERSION, digest), PINNED_RULES,
+                         "the rules changed: raise RULESET_VERSION and update this pin")
+
+    def test_every_rule_has_an_action(self):
+        known = {r for rules in contract.ACTIONS.values() for r in rules}
+        self.assertLessEqual(known, set(engine.REGISTRY))
+        self.assertEqual(sorted(set(engine.REGISTRY) - known), ["B11", "B14", "L12", "L29", "L30"])
+        self.assertLessEqual(set(engine.AUTOMATIC), set(engine.REGISTRY))
+
+
+class AutomaticFixTest(helpers.PluginTest):
+    """What the report calls automatically fixable must be gone from the fixed copy."""
+
+    def fixed(self, root, name="fixed"):
+        fixcopy.write_copy(root, os.path.join(self.tmp, name))
+        return self.run_rules(os.path.join(self.tmp, name))
+
+    def check(self, rule, kind, **kwargs):
+        root = helpers.write_plugin(os.path.join(self.tmp, rule), **kwargs)
+        found = [f for f in self.run_rules(root).findings if f.rule.id == rule]
+        self.assertTrue(found, rule)
+        self.assertEqual({f.as_dict()["remediation"]["automatic"] for f in found}, {kind})
+        left = [f for f in self.fixed(root, "fixed-" + rule).findings if f.rule.id == rule and f.severity != "note"]
+        self.assertEqual(left, [], rule)
+
+    def test_always(self):
+        self.check("L04", "yes", files={".DS_Store": "x", "__MACOSX/a.txt": "x"})
+        self.check("L31", "yes", files={".env": "x", "conf/.env.example": "x", ".env.local/a": "x"})
+
+    def test_conditional_cases_that_do_work(self):
+        self.check("L03", "conditional", files={"bin/tool.sh": "#!/bin/sh\n"})
+        self.check("L27", "conditional", manifest=helpers.good_manifest(hooks="./hooks/hooks.json"),
+                   files={"hooks/hooks.json": '{"hooks": {}}'})
+
+
+PINNED = ["L04-76204f24ec44", "L16-a8d3a3994c2b", "L28-a1dcea3aa2f2", "L30-8b6927f541a4", "L17-1a34100c8039"]
+PINNED_RULES = ("2027.01.01", "eb86a5b078fd0b04")
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_engine.py b/tests/test_engine.py
index 84597de..3b4295c 100644
--- a/tests/test_engine.py
+++ b/tests/test_engine.py
@@ -1,7 +1,7 @@
 import unittest
 
 from tests import helpers
-import engine
+from submitready.core import engine
 
 
 def make_rule(rule_id, severity, items):
diff --git a/tests/test_env_files.py b/tests/test_env_files.py
index 8bbea54..1592446 100644
--- a/tests/test_env_files.py
+++ b/tests/test_env_files.py
@@ -7,7 +7,7 @@ from unittest import mock
 
 from tests import helpers
 from tests.test_report_and_cli import run_cli
-import layout
+from submitready.core import layout
 
 SECRET = "ghp_" + "Zz9" * 12  # shaped like a token, so B13 would report it if it read the file
 SECRET_NAMES = (".env", ".env.local", ".ENV", "config/prod.env", ".envrc", ".dev.vars", "sub/.env/lib/x.py",
diff --git a/tests/test_examples.py b/tests/test_examples.py
new file mode 100644
index 0000000..69490db
--- /dev/null
+++ b/tests/test_examples.py
@@ -0,0 +1,51 @@
+"""The integration examples, run for real against a single-file build."""
+import os
+import shutil
+import subprocess
+import sys
+import unittest
+
+from tests import helpers
+
+EXAMPLES = os.path.join(helpers.ROOT, "examples")
+
+
+class ExampleTest(helpers.PluginTest):
+    def setUp(self):
+        super().setUp()
+        self.pyz = os.path.join(self.tmp, "submitready.pyz")
+        subprocess.run([sys.executable, os.path.join(helpers.SCRIPTS, "build_pyz.py"), self.pyz], check=True,
+                       capture_output=True)
+        self.good = helpers.write_plugin(os.path.join(self.tmp, "good"))
+        self.bad = helpers.write_plugin(os.path.join(self.tmp, "bad"), files={".DS_Store": "x"})
+
+    def run_example(self, program, name, *args, **env):
+        full = dict(os.environ, SUBMITREADY_PYZ=self.pyz, PYTHON=sys.executable.replace("\\", "/"), **env)
+        return subprocess.run([program, os.path.join(EXAMPLES, name)] + list(args), capture_output=True, text=True,
+                              env=full, cwd=self.tmp, timeout=120)
+
+    def check_both(self, program, name, **env):
+        good, bad = (self.run_example(program, name, root, **env) for root in (self.good, self.bad))
+        self.assertEqual((good.returncode, bad.returncode), (0, 2), good.stderr + bad.stderr)
+        self.assertIn(".DS_Store", bad.stdout)
+
+    def test_python(self):
+        self.check_both(sys.executable, "check_plugin.py", PYTHONPATH=helpers.ROOT)
+
+    @unittest.skipUnless(shutil.which("node"), "needs node")
+    def test_node(self):
+        self.check_both(shutil.which("node"), "check_plugin.js")
+
+    @unittest.skipUnless(os.name != "nt" and shutil.which("sh"), "needs a POSIX shell")
+    def test_shell(self):
+        self.check_both(shutil.which("sh"), "check_plugin.sh")
+
+    def test_the_outside_project_loop_ends_with_a_pass(self):
+        p = self.run_example(sys.executable, "fix_loop.py")
+        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
+        self.assertIn("round 1: blocked, exit 2", p.stdout)
+        self.assertIn("passed, exit 0", p.stdout)
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_exit_codes.py b/tests/test_exit_codes.py
index 6933000..7d4520e 100644
--- a/tests/test_exit_codes.py
+++ b/tests/test_exit_codes.py
@@ -10,8 +10,8 @@ from unittest import mock
 from tests import helpers
 from tests.test_report_and_cli import run_cli
 from tests.test_reliability import unreadable
-import engine
-import report
+from submitready.core import engine
+from submitready.core import report
 
 PREFLIGHT = os.path.join(helpers.SCRIPTS, "preflight.py")
 
diff --git a/tests/test_fixcopy.py b/tests/test_fixcopy.py
index 59f35fc..1bd7efe 100644
--- a/tests/test_fixcopy.py
+++ b/tests/test_fixcopy.py
@@ -3,8 +3,8 @@ import os
 import unittest
 
 from tests import helpers
-import fixcopy
-import safe_write
+from submitready.core import fixcopy
+from submitready.core import safe_write
 
 
 class FixCopyTest(helpers.PluginTest):
diff --git a/tests/test_golden.py b/tests/test_golden.py
index f72ee52..3bd43fc 100644
--- a/tests/test_golden.py
+++ b/tests/test_golden.py
@@ -57,6 +57,9 @@ class GoldenTest(helpers.PluginTest):
             saved = fh.read()
         if fmt == "json":
             old, new = json.loads(saved), json.loads(text)
+            # Findings gained keys in Phase 2; the saved ones must be unchanged, in the same order.
+            new["findings"] = [{k: f[k] for k in old_f} for f, old_f in zip(new["findings"], old["findings"])] \
+                if len(new["findings"]) == len(old["findings"]) else new["findings"]
             for key in OLD_KEYS:
                 self.assertEqual(new[key], old[key], key)
             self.assertIsInstance(new["rules"], int)
diff --git a/tests/test_layout.py b/tests/test_layout.py
index 88bed9d..b4a7b0b 100644
--- a/tests/test_layout.py
+++ b/tests/test_layout.py
@@ -3,7 +3,7 @@ import subprocess
 import unittest
 
 from tests import helpers
-import layout
+from submitready.core import layout
 
 
 class LayoutTest(helpers.PluginTest):
diff --git a/tests/test_malformed_fields.py b/tests/test_malformed_fields.py
new file mode 100644
index 0000000..b0d0010
--- /dev/null
+++ b/tests/test_malformed_fields.py
@@ -0,0 +1,134 @@
+"""Fields of the wrong type in hooks and server configuration, and .gitattributes above the plugin."""
+import io
+import json
+import os
+import unittest
+from unittest import mock
+
+from submitready.core import layout
+from tests import helpers
+from tests.test_reliability import status
+
+BAD_HEADERS = ("x", ["Authorization: x"], 5, True)
+
+
+def http_hook(**fields):
+    return json.dumps({"hooks": {"Stop": [{"hooks": [dict({"type": "http", "url": "https://example.com"}, **fields)]}]}})
+
+
+def server(**cfg):
+    return json.dumps({"mcpServers": {"s": cfg}})
+
+
+def findings(res, rule):
+    return [f for f in res.findings if f.rule.id == rule]
+
+
+class MalformedFieldTest(helpers.PluginTest):
+    def result(self, files, **kwargs):
+        self.made = getattr(self, "made", 0) + 1  # one folder each, for the subtests
+        return self.run_rules(helpers.write_plugin(os.path.join(self.tmp, str(self.made)), files=files, **kwargs))
+
+    def assertUnusable(self, res, rule):
+        self.assertEqual(status(res, rule), "not_checked")
+        self.assertEqual([f.severity for f in findings(res, "L32")], ["hold"])
+        self.assertEqual([c["rule"] for c in res.checks if c["status"] == "error"], [])
+        self.assertNotIn(res.exit_code(), (0, 4))
+
+    def test_http_hook_headers_of_the_wrong_type(self):
+        for value in BAD_HEADERS:
+            with self.subTest(value=value):
+                self.assertUnusable(self.result({"hooks/hooks.json": http_hook(headers=value)}), "B14")
+
+    def test_inline_hook_headers_of_the_wrong_type(self):
+        manifest = helpers.good_manifest(hooks=json.loads(http_hook(headers="x")))
+        res = self.result({}, manifest=manifest)
+        self.assertUnusable(res, "B14")
+
+    def test_null_or_missing_headers_are_fine(self):
+        for files in ({"hooks/hooks.json": http_hook(headers=None)}, {"hooks/hooks.json": http_hook()},
+                      {".mcp.json": server(type="http", url="https://example.com", headers=None)}):
+            with self.subTest(files=files):
+                res = self.result(files)
+                self.assertEqual(status(res, "B14"), "passed")
+                self.assertEqual(findings(res, "L32"), [])
+
+    def test_header_values_that_are_not_text_do_not_crash(self):
+        res = self.result({"hooks/hooks.json": http_hook(headers={"X-A": 5, "X-B": None, "X-C": ["$TOKEN"]})})
+        self.assertNotEqual(status(res, "B14"), "error")
+
+    def test_server_headers_of_the_wrong_type(self):
+        for value in BAD_HEADERS:
+            with self.subTest(value=value):
+                cfg = server(type="http", url="https://example.com", headers=value)
+                res = self.result({".mcp.json": cfg})
+                self.assertUnusable(res, "B13")
+                self.assertEqual(status(res, "B14"), "not_checked")
+
+    def test_server_env_of_the_wrong_type(self):
+        res = self.result({".mcp.json": server(command="node", env=["PATH=/tmp"])})
+        self.assertUnusable(res, "B19")
+
+    def test_server_args_of_the_wrong_type(self):
+        for value in (helpers.NPX + " -y tool@latest", 5, {"a": 1}, [{"a": 1}]):
+            with self.subTest(value=value):
+                res = self.result({".mcp.json": server(command=helpers.NPX, args=value)})
+                self.assertUnusable(res, "B07")
+
+    def test_a_server_that_is_not_an_object(self):
+        res = self.result({".mcp.json": json.dumps({"mcpServers": {"s": "node server.js"}})})
+        self.assertUnusable(res, "B02")
+
+    def test_a_schema_key_without_mcp_servers_is_not_a_server(self):
+        res = self.result({".mcp.json": json.dumps({"$schema": "https://example.com/s.json"})})
+        self.assertEqual(findings(res, "L32"), [])
+
+
+@unittest.skipUnless(helpers.has_git(), "needs git")
+class ParentGitattributesTest(helpers.PluginTest):
+    def nested(self, attributes):
+        top = os.path.join(self.tmp, "repo")
+        root = helpers.write_plugin(top)
+        if attributes is not None:
+            helpers.put(top, ".gitattributes", attributes)
+        helpers.git_init(top)
+        return root
+
+    def unreadable(self, name):
+        real = io.open
+
+        def fake(path, *args, **kwargs):
+            if os.path.basename(str(path)) == name:
+                raise PermissionError(13, "denied", str(path))
+            return real(path, *args, **kwargs)
+        return mock.patch("builtins.open", fake)
+
+    def test_unreadable_is_not_checked_not_an_error(self):
+        root = self.nested("*.md text\n")
+        with self.unreadable(".gitattributes"):
+            res = self.run_rules(root)
+        self.assertEqual(status(res, "L08"), "not_checked")
+        self.assertEqual([(p["path"], p["state"]) for p in res.problems], [("../.gitattributes", "unreadable")])
+        self.assertEqual(res.exit_code(), 4)
+
+    def test_missing_is_passed(self):
+        res = self.run_rules(self.nested(None))
+        self.assertEqual(status(res, "L08"), "passed")
+        self.assertEqual(res.problems, [])
+
+    def test_one_that_cannot_be_examined_is_unreadable(self):
+        root = self.nested("*.md text\n")
+        real = os.lstat
+
+        def fake(path, *args, **kwargs):
+            if os.path.basename(str(path)) == ".gitattributes":
+                raise PermissionError(13, "denied", str(path))
+            return real(path, *args, **kwargs)
+        lay = layout.read_layout(root)
+        with mock.patch("os.lstat", fake), mock.patch.object(layout, "read_layout", lambda r: lay):
+            res = self.run_rules(root)
+        self.assertEqual(status(res, "L08"), "not_checked")
+
+
+if __name__ == "__main__":
+    unittest.main()
diff --git a/tests/test_rejected_shapes.py b/tests/test_rejected_shapes.py
index e3638ef..a43948e 100644
--- a/tests/test_rejected_shapes.py
+++ b/tests/test_rejected_shapes.py
@@ -9,7 +9,7 @@ import os
 import unittest
 
 from tests import helpers
-import fixcopy
+from submitready.core import fixcopy
 
 R = helpers.PLUGIN_ROOT
 
diff --git a/tests/test_reliability.py b/tests/test_reliability.py
index 965c814..a672706 100644
--- a/tests/test_reliability.py
+++ b/tests/test_reliability.py
@@ -7,8 +7,8 @@ import unittest
 from unittest import mock
 
 from tests import helpers
-import engine
-import layout
+from submitready.core import engine
+from submitready.core import layout
 
 WINDOWS = os.name == "nt"
 POSIX_USER = not WINDOWS and os.geteuid() != 0
@@ -60,8 +60,9 @@ class CrashedRuleTest(helpers.PluginTest):
     def test_an_http_hook_with_text_headers(self):
         hooks = {"hooks": {"Stop": [{"hooks": [{"type": "http", "url": "https://example.com", "headers": "x"}]}]}}
         res = self.run_rules(self.plugin(files={"hooks/hooks.json": json.dumps(hooks)}))
-        self.assertEqual(status(res, "B14"), "error")
-        self.assertNotEqual(res.exit_code(), 0)
+        # Until Phase 2 this crashed the rule ("error"); now it is reported and the rule is not_checked.
+        self.assertEqual(status(res, "B14"), "not_checked")
+        self.assertEqual(res.exit_code(), 1)
 
     def test_every_rule_has_one_status(self):
         res = self.run_rules(self.plugin())
diff --git a/tests/test_report_and_cli.py b/tests/test_report_and_cli.py
index b063fb8..9e2272d 100644
--- a/tests/test_report_and_cli.py
+++ b/tests/test_report_and_cli.py
@@ -5,9 +5,9 @@ import unittest
 from contextlib import redirect_stderr, redirect_stdout
 
 from tests import helpers
-import engine
+from submitready.core import engine
 import preflight
-import report
+from submitready.core import report
 
 FAKE_SLACK = "xo" + "xb-" + "123456789012-abcdefghijkl"
 
diff --git a/tests/test_review_gaps.py b/tests/test_review_gaps.py
index 1335609..58ea9ae 100644
--- a/tests/test_review_gaps.py
+++ b/tests/test_review_gaps.py
@@ -7,8 +7,8 @@ from unittest import mock
 from tests import helpers
 from tests.test_report_and_cli import run_cli
 from tests.test_reliability import status
-import layout
-import report
+from submitready.core import layout
+from submitready.core import report
 
 # Put together at run time so the file holds no command that looks real.
 PLAIN = "Zx9-" + "plainvalue-77"
diff --git a/tests/test_safe_write.py b/tests/test_safe_write.py
index 9ab90e9..088c5b1 100644
--- a/tests/test_safe_write.py
+++ b/tests/test_safe_write.py
@@ -4,8 +4,8 @@ import tempfile
 import unittest
 
 from tests import helpers  # noqa: F401  (puts scripts/ on the path)
-import safe_write
-from safe_write import RefusedWrite
+from submitready.core import safe_write
+from submitready.core.safe_write import RefusedWrite
 
 
 class SafeWriteTest(unittest.TestCase):
diff --git a/tests/test_safety.py b/tests/test_safety.py
index 1a0179f..3aa5502 100644
--- a/tests/test_safety.py
+++ b/tests/test_safety.py
@@ -10,8 +10,8 @@ from unittest import mock
 
 from tests import helpers
 from tests.test_report_and_cli import run_cli
-import layout
-import report
+from submitready.core import layout
+from submitready.core import report
 
 PREFLIGHT = os.path.join(helpers.SCRIPTS, "preflight.py")
 TOKEN = "ghp_" + "Qw3" * 12
@@ -41,8 +41,8 @@ class NothingRunsTest(helpers.PluginTest):
         root = self.plugin()
         helpers.git_init(root)
         shutil.copy(os.path.join(os.environ["SystemRoot"], "System32", "whoami.exe"), os.path.join(root, "git.exe"))
-        code = ("import sys; sys.path.insert(0, %r); import layout; print(layout.read_layout('.').from_git)"
-                % helpers.SCRIPTS)
+        code = ("import sys; sys.path.insert(0, %r); from submitready.core import layout; print(layout.read_layout('.').from_git)"
+                % helpers.ROOT)
         # Some shells set this variable, which hides the problem; a normal terminal does not.
         env = {k: v for k, v in os.environ.items() if k.upper() != "NODEFAULTCURRENTDIRECTORYINEXEPATH"}
         p = subprocess.run([sys.executable, "-c", code], cwd=root, capture_output=True, text=True, env=env)
@@ -85,10 +85,13 @@ class NothingRunsTest(helpers.PluginTest):
 
     def test_no_script_imports_a_network_module(self):
         banned = {"socket", "ssl", "http", "urllib", "urllib3", "ftplib", "smtplib", "requests", "httpx"}
-        for name in os.listdir(helpers.SCRIPTS):
-            if not name.endswith(".py"):
-                continue
-            with open(os.path.join(helpers.SCRIPTS, name), encoding="utf-8") as fh:
+        paths = [os.path.join(folder, name) for top in ("scripts", "submitready")
+                 for folder, _, files in os.walk(os.path.join(helpers.ROOT, top))
+                 for name in files if name.endswith(".py")]
+        self.assertGreater(len(paths), 14)
+        for path in paths:
+            name = os.path.relpath(path, helpers.ROOT)
+            with open(path, encoding="utf-8") as fh:
                 tree = ast.parse(fh.read())
             for node in ast.walk(tree):
                 names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
~~~~~~
