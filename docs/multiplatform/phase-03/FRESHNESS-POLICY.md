# Freshness policy

These intervals are SubmitReady's own maintenance choice, not a marketplace requirement.

| Kind of source | Days | Sources |
| - | - | - |
| Submission and eligibility policy | 30 | CL-CHECK, CL-ISSUE-7024, BR-PORTAL |
| Technical requirement | 90 | CL-BUILD, CL-ORGSYNC |
| Stable file format reference | 180 | CL-MANIFEST |
| Internal | never | BR-HOUSE |

- A source is stale the day after `last checked + interval`. A source never read is stale.
- A stale source changes no verdict by default. The JSON lists it under `freshness.stale_sources` with the rules that ran on it, each finding carries `stale`, and Markdown and text reports add a section only when something is stale.
- `--strict-freshness` turns an exit code of 0 into 4 (incomplete). It never softens 1 or 2.
- `--review-days policy=60` (repeatable) changes an interval; `--as-of YYYY-MM-DD` sets the day. The API has `review_days`, `as_of` and `strict_freshness`. Nothing in a checked plugin can set them.
- Nothing is looked up online. A date moves only when a person reads the source again, compares its rules, and edits sources.py and catalogue.py.

## First due dates

BR-PORTAL 2027-01-30, CL-CHECK and CL-ISSUE-7024 2027-02-01, CL-BUILD and CL-ORGSYNC 2027-04-02, CL-MANIFEST 2027-07-01. A CI job that uses strict mode starts returning 4 on 2027-01-31 unless the portal report has been read again.
