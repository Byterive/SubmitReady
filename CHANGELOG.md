# Changelog

## 0.1.0 (unreleased)

- Claude rule changes (rule set 2027.01.02.4): option values in shell-form hook
  commands, exec-form hook arguments, network use and README mention of
  headersHelper and monitor commands, block quotes in the README count, and one
  missing file reported by two rules shown once.
- Claude rule changes (rule set 2027.01.02.3): missing component paths, theme
  and monitor path forms, backslashes, reserved server names, sdk servers,
  headersHelper and monitor commands, and indented code in the README. Each
  rule says whether the directory or Claude Code is what fails.
- Claude rule changes (rule set 2027.01.02.1): fewer false positives in links,
  names, README counting, bundle paths, server environment and manifest fields;
  more Git attributes that rewrite files; six provisional warnings (B22 to B25,
  L33, L34). See docs/migration.md for every result that changes.
- First version: 53 rules from the plugin pre-submission checklist, the plugins
  reference and the build guide, read on 31 December 2026.
- L28: files accepted only from Verified organizations, from the portal's
  Validate report of 31 December 2026.
- L24 follows the portal: an image or font named in code is refused without
  Verified status. L17 asks for `.claude-plugin/icon.png`, which needs no
  icon field.
- B21 warns about words the directory policy check is reported to match.
- Markdown, text and JSON reports with a fix step for each finding; credentials
  are masked.
- `--fix-to` writes a fixed copy to a new folder and checks the copy.
- Every rule has a status. A check that crashed or could not read what it needs
  is never counted as passed.
- Exit code 4 means incomplete. Usage errors and failures inside the checker exit
  3 (they were 2 and 1).
- Environment files are flagged by name (L31) and never opened or copied.
- Installable with pip or pipx: a `submitready` command (check, rules list,
  version), a Python API, and a single-file build. `scripts/preflight.py` still
  runs with nothing installed.
- Versioned JSON report with a schema, stable finding ids, the technical
  verdict kept apart from publishing eligibility, evidence type and fix
  information. `--fix-to` shows the original's verdict and the copy's.
- HTTP hook headers, and server headers, env and args, of the wrong type are
  reported instead of crashing a rule or passing unread.
- Broken, missing or unusable configuration files are reported (L32).
- Every rule declares a category, description, confidence, evidence and tests;
  sources are registered with the day they were read and a review interval.
  Stale evidence is listed; `--strict-freshness` makes it stop a pass.
- JSON schema 1.1 and rules 2027.01.02. Finding ids no longer depend on the
  wording of a message. They changed once: `examples/migrate_ids.py` matches old
  to new. Confidence is now filled in, and a few findings that are SubmitReady's
  advice or inference are no longer labelled as official.
- Git is run by its full path, never from the folder being checked, and `GIT_*`
  variables from the caller are ignored.
- Commands and URLs in findings are masked before they are shown.
- A fixed copy keeps what was not checked in the original.
- The verdict says not verified when checks did not run.
- New JSON keys: `exit_code`, `check_counts`, `checks`, `problems`.
- `plugin-preflight` skill.
- Tests on dummy plugins, including shapes of five plugins the directory sent
  back, and a self-check.
