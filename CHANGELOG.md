# Changelog

## 0.1.0 (unreleased)

- First version: 51 rules from the plugin pre-submission checklist, the plugins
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
- `plugin-preflight` skill.
- Tests on dummy plugins, including shapes of five plugins the directory sent
  back, and a self-check.
