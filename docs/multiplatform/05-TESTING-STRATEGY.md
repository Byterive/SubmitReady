---
title: Testing strategy
summary: Unit, integration, regression, compatibility, security and real-world validation plans, including read-only repository candidates.
keywords: [testing, regression, security, real-world, fixtures]
status: draft
updated: 2027-01-01
---

# Testing strategy

Standard-library `unittest` only. Fixtures are built at run time in temporary
folders, as `tests/helpers.py` does now, so no foreign manifest is committed
into the shipped plugin.

## 1. Layers

| layer | what | gate |
|-|-|-|
| unit | each rule: one triggering and one clean case; limits tested at the limit and one over | every commit |
| unit | loaders: bad JSON and TOML, wrong types at every level, unknown `$schema` | every commit |
| integration | CLI flags, exit codes, each format, `--all-targets`, `--compatibility`, `--fix-to` | every commit |
| regression | golden Markdown, text and JSON for fixed Claude fixtures, captured before refactoring | every commit |
| regression | D1 to D4 and D8 to D10 from the audit | Phase 1, done |
| compatibility | one source built for four targets; matrix matches expected | Phase 9 |
| meta | every rule has metadata, a source and both test cases | Phase 3 |
| security | see below | every commit |
| real-world | compare with native validators and portals | each release |

## 2. Security tests

| case | expectation |
|-|-|
| a plugin with a script, hook and `conftest.py` that would write a marker file | marker never appears |
| file named like a standard module inside the plugin | not imported; checker runs with `-I` |
| links and junctions leading outside | not followed; reported |
| hostile `.gitconfig` and git hooks in the inspected repository | no program runs during file listing |
| deeply nested JSON, very large file, very long line | reported, no crash, bounded time |
| patterns against adversarial text | each regular expression finishes within a time bound |
| credentials in files, manifests, native validator output | never printed in full |
| `.env` present | content never read |
| output paths inside the plugin, over inputs, through links | refused |
| file system snapshot before and after | identical |
| imports of every script | no network module |

Today a `.env` file that git does not ignore is read, and `--fix-to` copies it
(audit D8, code reading). The test uses fake values in a temporary folder and
fails until Phase 1.

**Superseded:** fixed in Phase 1; the test passes.

## 3. Platforms to run on

Windows, Linux and macOS; Python 3.11 and the newest. Today only Windows and
3.14 have evidence. Linux runs can be local (WSL) while GitHub CI is
unavailable.

## 4. Real-world validation

Read-only candidates, for Phase 12, not run yet:

| repository | why |
|-|-|
| Byterive/game-craft-2d | images, tests naming assets, scripts |
| Byterive/idea2spec | small skills plugin |
| Byterive/guidebook | Python program, theme files |
| Byterive/kickoff | many files, hooks, large set |
| Byterive/unity-game-kit | domain plugin |
| Byterive/cachepulse | mods or hooks with code |
| Byterive/SubmitReady | self-check |

No NetSuite repository is included.

Procedure for each: record the commit; clone into a new empty folder with
hooks and submodules off and no install step; run SubmitReady with `-I` from
our own folder; run a native validator only where it is installed and only with
`--native`; compare; delete the clone after asking. Nothing is pushed, opened
as an issue or changed.

Results are stored outside the shipped plugin. A difference from a portal or
validator becomes a test first, then a rule change with its new date.

## 5. Tools needed and not present

`agy` and `gemini` are not installed on the development machine; `codex` is
not either. Until they are, native-validator integration is tested with a fake
executable and marked unverified against the real tool.

## 6. Definition of done for a rule

Official or portal evidence with date; triggering and clean tests; message says
what and where; fix step; shows in `--list-rules`; README limits updated.
