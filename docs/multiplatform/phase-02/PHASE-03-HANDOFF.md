# Handoff to Phase 3: rule metadata, evidence and sources

Phase 3 has not been started.

## What Phase 2 leaves in place

- `Rule` holds id, title, severity, source, fix, check, checked date and an applies test.
- Evidence type comes from `engine.EVIDENCE` by source. Remediation comes from `contract.ACTIONS` and `engine.AUTOMATIC` by rule id.
- `submitready rules list --format json` and `list_rules()` publish these.
- `ruleset_version` is pinned by a test over id, severity, source and date.

## Suggested shape

1. Give `rule()` the metadata as arguments (evidence type, confidence, last verified, publisher verification level, manifest version, test reference), and drop the three tables.
2. A source registry: one entry per source URL with its kind and date read, checked against docs/multiplatform/09-SOURCE-REGISTRY.md.
3. A test that every rule names a source, a date and a regression test.
4. Give every rule a key for its findings, so ids stop depending on wording. This changes ids once: do it before anyone stores them, and raise `ruleset_version`.
5. New finding fields raise `schema_version` to 1.1.

## Keep

Golden reports unchanged; existing finding keys; the API names; preflight.py without an install.

## Decide first

- What `confidence` may be (a fixed set of words or a number), and who sets it.
- Whether a rule past a certain age is marked stale, and what that does to the verdict.
