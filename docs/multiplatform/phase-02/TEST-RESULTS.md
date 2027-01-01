# Phase 2 test results

Run on 2027-01-02 against commit 46b2cf4, the last code commit. The install lifecycle, clean-copy plugin, live skill and schema checks below were all repeated on it.

| environment | tests | result |
|-|-|-|
| Windows 11, Python 3.14.6 | 255 | OK, 5 skipped |
| Windows 11, Python 3.13.17 | 255 | OK, 5 skipped |
| Windows 11, Python 3.11.9 | 255 | OK, 5 skipped |
| Linux (WSL Ubuntu), Python 3.14.4 | 255 | OK, 4 skipped |

Command: `python -m unittest discover -s tests -t .`

Skipped on Windows: two case-sensitivity tests, the POSIX permission test, the POSIX Git script test and the shell example. Skipped on Linux: two junction tests, the planted git.exe test and the Node.js example.

## Counts

| point | tests |
|-|-|
| end of Phase 1 (c37c744) | 202 |
| after main was merged (6afd5a5) | 204 |
| after the field fixes (5fd9e61) | 216 |
| after the contract (50c1223) | 231 |
| before the review fixes (3363ab2) | 252 |
| end of Phase 2 (46b2cf4) | 255 |

## Existing tests that changed

- Imports follow the package move (most files).
- tests/helpers.py puts the repository root on the path.
- test_golden: saved findings are compared key by key, since findings gained keys. Saved values did not change.
- test_reliability, HTTP hook with text headers: expected a crashed rule (`error`); now `not_checked` with exit 1.
- test_safety: the network-import scan covers the whole package, not only scripts/.

## Self-check

`python -I scripts/preflight.py . --verified`: exit 0 on Windows and Linux. `claude plugin validate . --profile directory` (2.1.357) passed with warnings during the move.

Without `--verified` it exits 2 (L28): scripts, pyproject.toml, and more than 500 KiB of files. See [REMAINING-ISSUES.md](REMAINING-ISSUES.md).

## Install lifecycle

Wheels built from `git archive` copies, installed into fresh environments, run from an unrelated folder holding planted json.py, argparse.py and submitready.py. After each install: version, check of a clean plugin (0), a faulty one (2), an unsupported target (3), rules list, and for pip the API and `python -I -m`.

| | install | upgrade to 0.1.1 | uninstall | reinstall |
|-|-|-|-|-|
| pip, Windows 3.14 | ok | ok | ok, no files left | ok |
| pip, Windows 3.11 | ok | ok | ok, no files left | ok |
| pip, Linux 3.14 | ok | ok | ok | ok |
| pipx 1.22.0, Windows 3.14 and 3.11 | ok | ok (`install --force`) | ok | ok |
| pipx, Linux | not tested: this system has no ensurepip | | | |

Linux pip was run through the pip wheel bundled with Windows Python, into an environment made with `--without-pip`. The 0.1.1 wheel was a throwaway copy with only the version changed.

## Other checks

- The report schema validated seven real outputs with the `jsonschema` library, including this repository's and both error shapes.
- The Claude plugin from a clean copy, no package installed: `python -I scripts/preflight.py` worked and wrote no cache files; `claude plugin validate` passed.
- One headless Claude Code run (haiku) with `--plugin-dir` on a faulty sample: the skill ran the script and reported the L04 verdict and exit code 2.

## Not tested

macOS; Linux on 3.11 and 3.13; GitHub CI for this branch (not pushed); the portal's Validate; the skill in Claude Desktop or Cowork; use of the API from several threads.
