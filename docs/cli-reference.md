---
title: Command line reference
summary: Install, commands, options and exit codes of submitready.
keywords: [cli, options, exit codes]
status: final
updated: 2027-01-02
---

# Command line reference

## Install

Nothing is published to PyPI, and who owns the name there is not checked. Install from a copy of the repository or from a wheel built from it:

    python -m pip install ./SubmitReady
    pipx install ./SubmitReady

    python -m pip wheel --no-deps -w dist ./SubmitReady
    python -m pip install --no-index dist/submitready-0.1.0-py3-none-any.whl

Building downloads setuptools from PyPI. Running SubmitReady needs nothing but Python 3.11 or later and, for repository checks, Git.

Without installing:

    python scripts/preflight.py PLUGIN
    python scripts/build_pyz.py dist/submitready.pyz
    python submitready.pyz check PLUGIN

## Commands

    submitready check [PLUGIN] [--target claude] [--format md|text|json]
                      [--out FILE] [--replace] [--verified] [--fix-to NEW_FOLDER]
                      [--strict-freshness] [--as-of YYYY-MM-DD] [--review-days KIND=DAYS]
    submitready rules list [--format text|json]
    submitready version [--format text|json]
    submitready --version

| option | meaning |
|-|-|
| PLUGIN | plugin folder, or a repository holding one plugin; default: the current folder |
| --target | `claude` only; anything else exits 3 |
| --format | default md; json is written as UTF-8 |
| --out, --replace | write the report to a file; never inside the checked plugin |
| --verified | you state that the publishing organization has Verified status |
| --fix-to | write a fixed copy to a folder that does not exist, and check it |
| --strict-freshness | exit 4 instead of 0 when a rule's source is past its review date |
| --as-of | judge how old the sources are on this day instead of today |
| --review-days | change a review interval: policy (30), technical (90) or format (180); may be repeated |

`scripts/preflight.py` takes the same options except the subcommands, plus `--list-rules`.

Nothing is ever asked. Reports go to standard output; notes and errors go to standard error.

## Exit codes

| code | meaning | technical_verdict |
|-|-|-|
| 0 | nothing blocks, holds or was left unchecked | passed |
| 1 | held for a person to check | held |
| 2 | blocked, refused or validation stops | blocked |
| 3 | usage error, or nothing could be checked | not_run |
| 4 | a check could not run to the end, or, with --strict-freshness, a source is past its review date | incomplete |

When several apply: 3, then 2, 1, 4, 0. A passing code is not marketplace approval.

## Running from a folder you don't trust

Use the installed `submitready` command, or `python -I -m submitready`, or `python -I scripts/preflight.py`.

Plain `python -m submitready` puts the current folder first on Python's module path. SubmitReady removes it once it starts, but Python reads `importlib` and `runpy` from there before that, and a folder there named `submitready` replaces the package altogether. Both are how `python -m` works.
