# Source registry

Generated from submitready/core/sources.py. The rule lists are derived from the rules.

## CL-CHECK: Plugin pre-submission checklist

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://claude.com/docs/plugins/pre-submission-checklist |
| Evidence type | official |
| Last checked | 2027-01-02 |
| Review interval | 30 days (policy), due 2027-02-01 |
| Rules (45) | B01, B02, B03, B04, B05, B06, B07, B08, B09, B10, B11, B12, B13, B14, B15, B16, B17, B18, B19, B20, L01, L02, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14, L15, L16, L18, L19, L20, L21, L22, L24, L25, L26, L27, L28 |
| Notes and conflicts | Calls a lockfile install and a local server file held; portal reports say they are refused without Verified status. |

## CL-MANIFEST: Plugin manifest reference

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://code.claude.com/docs/en/plugins/manifest-reference |
| Evidence type | official |
| Last checked | 2027-01-02 |
| Review interval | 180 days (format), due 2027-07-01 |
| Rules (6) | L17, L18, L21, L23, L29, L30 |
| Notes and conflicts | none |

## CL-BUILD: Build a plugin

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://claude.com/docs/plugins/build |
| Evidence type | official |
| Last checked | 2027-01-02 |
| Review interval | 90 days (technical), due 2027-04-02 |
| Rules (1) | L03 |
| Notes and conflicts | States what installs on each app, not what the directory refuses. |

## CL-ORGSYNC: Distribute plugins to your organization

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://claude.com/docs/plugins/org-sync |
| Evidence type | official |
| Last checked | 2027-01-02 |
| Review interval | 90 days (technical), due 2027-04-02 |
| Rules (1) | L03 |
| Notes and conflicts | About organization settings, not the public directory. |

## CL-ISSUE-7024: Issue 7024: how can an organization become Verified?

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://github.com/anthropics/claude-plugins-official/issues/7024 |
| Evidence type | community |
| Last checked | 2027-01-02 |
| Review interval | 30 days (policy), due 2027-02-01 |
| Rules (4) | B01, B02, B11, L28 |
| Notes and conflicts | Publishers quote portal refusals that the checklist does not state, including that the rule on hooks covers hooks of every type. One relays a support reply saying mcp_tool hooks limits are undocumented. Others report verification refused without a registered business. |

## BR-PORTAL: Byterive's own Validate report

| Field | Value |
| - | - |
| Platform | claude |
| URL | https://claude.ai/directory/manage |
| Evidence type | portal_observed |
| Last checked | 2026-12-31 |
| Review interval | 30 days (policy), due 2027-01-30 |
| Rules (6) | B21, L17, L24, L28, L29, L30 |
| Notes and conflicts | One report, of one plugin, by an organization without Verified status. Needs the portal to read again. |

## BR-HOUSE: SubmitReady house rules

| Field | Value |
| - | - |
| Platform | submitready |
| URL | none (internal) |
| Evidence type | byterive_recommendation |
| Last checked | 2027-01-02 |
| Review interval | never stale |
| Rules (2) | L31, L32 |
| Notes and conflicts | Byterive's own advice. Not a marketplace requirement. |

## Not in the registry

docs/multiplatform/09-SOURCE-REGISTRY.md also lists pages that no rule rests on (the directory policy, the publishing and submission pages, pages of other platforms). They were not added: a source with no rule would go stale and could fail a strict run for nothing. The policy page was downloaded on 2027-01-02 and no rule was derived from it.
