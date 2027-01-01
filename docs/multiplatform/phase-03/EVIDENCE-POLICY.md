# Evidence policy

## Evidence types

| Type | Means |
| - | - |
| official | The platform's own documentation states it. |
| portal_observed | Byterive saw it in the developer portal. |
| community | Other publishers report it. |
| byterive_recommendation | Byterive's advice. Not a marketplace requirement. |
| inferred | SubmitReady's reading of a source that does not say it outright. |
| unknown | No source on record. |

A rule has one or more links, each a source and a type. The first is the rule's own source; the catalogue adds the rest. A single finding can carry its own link in place of the rule's, with its own type and confidence: that is how a house opinion inside an official rule is kept from being reported as official.

## Confidence

Confidence is about SubmitReady's claim: that what the rule reports is what the source says, and matters the way the result says. It is set by hand for each rule, never derived from the source's type.

| Value | Criteria |
| - | - |
| high | A source states the condition and the consequence outright, the check tests it directly, and the source was compared in this review. For a SubmitReady rule: a direct test of a fact about the files. |
| medium | A source states the requirement, but the check is our interpretation or a pattern, or the result we give goes further than the source, or sources conflict. |
| low | Only community reports, or a broad word or pattern list. |
| unknown | No evidence located, or not compared. Also the default for a rule without metadata. |

A source that does not agree with a rule's result is marked `conflicts` on its evidence link. Findings and `rules list` carry the mark, and Markdown reports list it as "Disagrees with the result of ...", never as support.

Enforced by tests: a conflict must be described and its source marked; it rules out high; community or inferred evidence alone rules out high.

## The words reports had before 1.1

`evidence_type` keeps its old values: official becomes official_documentation, community becomes community_report, byterive_recommendation and inferred become submitready_rule. The new `evidence` list carries the exact type.

## What was reviewed on 2027-01-02

- The Claude pages were downloaded again; they were identical to the copies of 2027-01-01. The checklist was read whole. Of the manifest reference, the field table, name rules, listing fields and path rules were read and the rest searched. The build and organization pages were searched for the passages used.
- Issue 7024 has a body and 59 comments; all were read, long ones only for their first 750 to 3000 characters.
- Each rule was compared with the passage it rests on. L24, L28, L30 and B21 keep 2026-12-31 because they rest on the portal report, which only a new Validate run can confirm.

Reading a page does not prove what the portal does.
