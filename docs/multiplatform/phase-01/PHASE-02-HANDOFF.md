---
title: Phase 2 handoff
summary: Recommended design for the standalone CLI, Python API and automation contract. Nothing of it is built.
keywords: [phase 2, cli, api, packaging, contract]
status: draft
updated: 2027-01-01
---

# Phase 2 handoff

Not started. It needs the Phase 1 review first, and Q58.

## What Phase 1 leaves ready

- `engine.run(folder, options)` returns findings, a status per rule and the
  files that could not be inspected. It prints nothing.
- The renderers take that result and return a string.
- Exit codes are decided in one place, `Result.exit_code()`.

## Recommended design

```text
submitready/
  __init__.py     version, public names: check(), list_rules()
  api.py          check(path, target="claude", verified=False) -> Result
  cli.py          check, rules list, version
  core/           today's engine, context, layout, configs, redact, report ...
  rules/          today's rule modules
scripts/preflight.py   thin wrapper, same options as today
pyproject.toml
```

- **API first:** the command line only parses arguments and calls `check()`.
- **Contract:** a `schema_version` string and a JSON schema kept in the
  repository, with a test that fails when a field changes type.
- **Eligibility:** its own field with `unknown` as the default, never derived
  from the technical verdict.
- **Finding id:** a stable hash of rule, path and description, so a CI job can
  compare runs.
- **Line numbers:** a `line` field where a rule knows it; null elsewhere.

## Q58: where the package lives

| option | for | against |
|-|-|-|
| A. move the code into `submitready/`, keep `scripts/preflight.py` | one copy, normal pip layout | the plugin's file layout changes; the skill and README need a check |
| B. package points at `scripts/` | nothing moves | flat modules named `engine`, `layout`, `report` would collide in site-packages |
| C. `src/submitready/` | cleanest for packaging | deeper paths inside a plugin |
| D. a separate repository for the package | plugin untouched | two copies of the rules, which the brief rules out |

Recommended: A.

## To check before building

- The skill runs `scripts/preflight.py` from the plugin folder, without any
  install. That must keep working.
- `pyproject.toml` is a file the directory accepts only from Verified
  organizations (rule L28). SubmitReady already needs that status for its
  scripts.
- Rule modules register themselves on import into one global registry.
- The package name `submitready` on PyPI: availability unknown.
