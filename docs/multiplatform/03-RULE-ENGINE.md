---
title: Rule engine design
summary: Rule metadata, check statuses, versioning, source tracking, and how the 50 existing rules map to platforms and evidence types.
keywords: [rules, metadata, status, evidence, versioning, migration]
status: draft
updated: 2027-01-01
---

# Rule engine design

Byterive recommendation; not built.

## 1. Rule metadata

| field | values | today |
|-|-|-|
| id | unique; existing `L` and `B` ids kept; new `S` (skills), `O`, `A`, `G` | id |
| platforms | list of targets | none |
| category | layout, manifest, listing, files, execution, network, credentials, components, policy | none |
| severity | stops, block, refused, hold, warning, note | severity |
| description | one line | title |
| source | id in the registry | URL string |
| verified | date per rule | one global date |
| evidence | official, portal, community, house | implied |
| confidence | high, medium, low | none |
| remediation | text | fix |
| autofix | yes or no | implied in fixcopy |
| publisher_level | any, unverified-only, verified-only | `options.verified` inside rules |
| manifest_versions | schema versions the rule applies to | none |
| tests | names of a passing and a failing test | none |

Existing rules get defaults (`platforms=("claude",)`), so the change can land
without editing fifty decorators at once.

Confidence: high when the source is official and read raw, or seen in the
portal more than once; medium for one portal sighting or a documented rule
whose matching we had to interpret; low for community reports and house rules.

## 2. Check status

Every selected rule ends in exactly one status, separate from severity.

| status | meaning | counts as passed |
|-|-|-|
| passed | ran and found nothing, or only notes | yes |
| failed | produced a finding of any result except Note | no |
| not_applicable | the plugin has nothing of that kind | not counted |
| not_checked | could have been checked, wasn't: unreadable or unparseable input, missing tool, unknown schema version | no |
| error | the rule raised | no |
| manual | no local check can decide it | no |

- `not_checked` and `error` make the verdict **Incomplete** (exit 4, see
  [02-ARCHITECTURE.md](02-ARCHITECTURE.md)).
- `manual` items are listed on every run, with the source. No rule is manual yet.
- When several apply, the order is error, not_checked, failed, then passed or
  not_applicable. Findings are kept whatever the status.
- A rule may not swallow a parse error; the loader records it once and every
  dependent rule is `not_checked`.
- An unknown `$schema` version is reported, never treated as the nearest one.

## 3. Versioning

- `ruleset_version` per platform, date based, shown in every report.
- A rule that changes meaning keeps its id and gains a new verified date with a
  CHANGELOG line. A rule that is withdrawn is marked superseded; its id is not
  reused.
- Manifest-version filtering picks rules from the declared `$schema`.

## 4. Source tracking

`sources.py` holds id, URL, type, read method and date, mirroring
[09-SOURCE-REGISTRY.md](09-SOURCE-REGISTRY.md). A test fails if a rule names a
missing source, or if a blocking rule cites a source that was not read raw or
seen in a portal. Community-only rules may block only after an explicit
decision (B01 and B02 are the existing cases: Q53 and Q50).

## 5. Existing rules

Shared column: whether the same check logic serves other targets.

| rules | subject | evidence | shared |
|-|-|-|-|
| L01, L02 | manifest present, readable | official | yes, per adapter |
| L03 | top-level `bin/` | official | no |
| L04 | system files | official | yes |
| L05, L06 | names, case collisions | official | yes |
| L07, L08 | plugin path, `.gitattributes` | official | no (GitHub intake specific) |
| L09 | links, submodules, LFS | official (differs, see audit) | yes |
| L10 to L14 | sizes, counts, binaries | official | logic yes, limits per platform |
| L15, L16 | README, licence | official | README presence varies; licence Claude only |
| L17 | icon | official field, house shape | per platform |
| L18 | name | official | per platform |
| L19 | look-alike characters | official | yes |
| L20, L21 | key spelling, paths | official | logic yes |
| L22, L23 | metadata, https links | official | per platform fields |
| L24 | image named in code | portal (conflicts with checklist) | no |
| L25 | front matter | official | yes |
| L26, L27 | folder spelling, hooks field | official | no |
| L28 | restricted files | portal | no |
| L29, L30 | unknown and foreign fields | portal | logic yes |
| B01, B02 | command hooks, local servers | community | no |
| B03, B04 | command paths | official | logic yes, variables per platform |
| B05, B06, B07 | MCP config, bundles, shell start | official | logic yes, file names per platform |
| B08 | scripts not followed | official | no |
| B09, B10, B11, B12 | launchers, installs, sources | official | detection yes, severity per platform |
| B13, B14 | credentials | official | yes |
| B15, B16 | disclosure, unreadable code | official | yes |
| B17 | README names scripts | house | yes, as warning |
| B18 | hooks file | official | per platform format |
| B19, B20 | server env, pre-approved tools | official | no |

On non-Claude targets a shared check takes that platform's severity, and is a
**warning** where the platform documents no such requirement. It never
inherits a Claude block.

## 6. New rule families (first cut)

| id range | examples | source |
|-|-|-|
| S | skill name pattern and folder match, description 1 to 1,024, non-empty body | SPEC-SKILLS |
| O | package name, semver, required description and author, listing limits at both stages, archive limits, icons, hooks or apps present, `plugin:skill` length, Claude-only parts | OA-ERRORS, OA-SUBMIT, OA-CLAUDE |
| A | schema conformance, kebab name, banned name prefixes, marketplace fields, logo size, ignored files, hooks and MCP shape | AG-BUILD, AG-HOOKS |
| G | root manifest, name matches folder, TOML commands parse, policy allow entries ignored, consumer shutdown notice | GC-REF, GC-END |

## 7. Regression references

Each rule names its tests. A meta-test checks that the names exist and that
each rule has one case that triggers it and one that does not.
