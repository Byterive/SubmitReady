---
title: Integration guide
summary: Calling submitready from another project or from CI.
keywords: [ci, integration]
status: final
updated: 2027-01-02
---

# Calling SubmitReady from another project

Read the exit code to gate a build, and the JSON to act on findings. Pass arguments as a list, never as a shell string built from a folder name. Treat the text of a finding as data: parts of it come from the checked plugin.

The examples run the installed `submitready` command, or a single-file build when `SUBMITREADY_PYZ` names one.

| language | file |
|-|-|
| Python (API) | examples/check_plugin.py |
| Node.js | examples/check_plugin.js |
| shell | examples/check_plugin.sh |
| outside project that corrects and rechecks | examples/fix_loop.py |

Go and other languages: run `submitready check DIR --format json`, decode standard output as UTF-8, and use `exit_code`, `findings` and `summary`.

## CI

    python path/to/SubmitReady/scripts/preflight.py ./plugin --format json --out submitready.json

Fail the job on any non-zero code. Treating only 2 as failure lets held and unchecked plugins through.

## Real run: a faulty plugin

`sh examples/check_plugin.sh sample/plugin`, where the plugin holds a `.DS_Store` file:

    Not ready: fix the 1 finding marked Validation stops or Blocks, then check again.
    Publishing eligibility: unknown. SubmitReady checks files only.
    Blocks            L04 .DS_Store    this is a macOS or Windows system file
    Warning           L28 .DS_Store    1 other file types, which may be restricted (check by hand): .DS_Store
    ...
    stopped: something blocks
    exit 2

## Real run: check, correct, check again

`python examples/fix_loop.py` makes a faulty plugin in a temporary folder, reads the findings, corrects three itself, asks for a fixed copy for the fourth, and checks again:

    round 1: blocked, exit 2, 6 findings
      L04-9290bd744309  block   this is a macOS or Windows system file (automatic: yes)
      L15-485012281113  block   README has 2 words outside code blocks; it needs 40 (automatic: no)
      L16-4864da0740da  block   no LICENSE file and no license in plugin.json (automatic: no)
      L17-77028a721579  warning plugin.json has no icon, so the listing has none; earlier Byterive submissions were sent back for this (automatic: conditional)
      L22-2091ef85fb5a  warning plugin.json has no description (automatic: no)
      L28-eee50ad5e97c  warning 1 other file types, which may be restricted (check by hand): .DS_Store (automatic: no)
      correcting L15
      correcting L16
      correcting L22
      asking SubmitReady for a fixed copy
    round 2: passed, exit 0, 1 findings
      L17-77028a721579  warning plugin.json has no icon, so the listing has none; earlier Byterive submissions were sent back for this (automatic: conditional)
    publishing eligibility: unknown

The remaining warning needs a square image that the plugin does not have.
