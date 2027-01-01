# Changelog

## 0.1.0 (unreleased)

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
- Broken, missing or unusable configuration files are reported (L32).
- Git is run by its full path, never from the folder being checked, and `GIT_*`
  variables from the caller are ignored.
- Commands and URLs in findings are masked before they are shown.
- A fixed copy keeps what was not checked in the original.
- The verdict says not verified when checks did not run.
- New JSON keys: `exit_code`, `check_counts`, `checks`, `problems`.
- `plugin-preflight` skill.
- Tests on dummy plugins, including shapes of five plugins the directory sent
  back, and a self-check.
