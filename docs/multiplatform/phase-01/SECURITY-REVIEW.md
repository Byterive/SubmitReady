---
title: Phase 1 security review
summary: Each security requirement with how it is met and tested, the two defects found on the way, and what stays open.
keywords: [phase 1, security, masking, git, environment files]
status: draft
updated: 2027-01-01
---

# Security review

A self-review by the author of the code. It is not an independent audit.

## Found during Phase 1 (not in the Phase 0 list)

**D9, running a program from the checked folder (high).** The old code started
`git` by name with the checked folder as working directory. On Windows that
search includes the current folder, so a `git.exe` placed in a plugin ran when
the checker was started from inside it. Reproduced with a renamed Windows tool.
Fixed: Git is looked up only in absolute PATH entries outside the folder and run
by full path.

**D10, credentials printed in full (high).** B01, B03 and B05 printed hook
commands and URLs as written, so a token or URL password appeared in the report.
Fixed: every finding, reason and error message is masked, and text is masked
before it is cut short. A second review pass found that a value after a flag and
a space (`--api-key VALUE`, which is also how a server's `args` list is printed),
`-u user:password` and `Authorization: token VALUE` still came through. Fixed in
67355cb.

## Requirements

| requirement | how | test |
|-|-|-|
| never execute or import plugin code or hooks | files are only read | planted `json.py`, `report.py`, hook script and `git.bat` leave no marker |
| no unsafe symlinks or junctions | both are links: listed, never entered or read | junction tests; existing symlink tests |
| no credentials in reports or exceptions | `redact.py`; crash diagnostics omit the message | masking test in three formats |
| never modify the source | unchanged design | snapshot before and after |
| no report over inspected files | `safe_write` refuses paths inside the plugin | existing tests |
| inspected content can't steer programs or imports | full path to Git; `GIT_*` variables dropped | D9 and environment tests |
| offline by default | no network module; Git with protocols and lazy fetch off | import scan of every script |
| safe fix copy | unchanged writer; environment files left out | copy tests |
| Git listing runs nothing from the repository | `fsmonitor`, untracked cache and hooks disabled; `ls-files` and `rev-parse` only | a repository config with commands: plain Git runs one, the checker none |

## Results that looked better than the check was

Also found on the second pass and fixed in 67355cb: a fixed copy could exit 0
although the original had a folder that could not be listed, or a Git that could
not be used; a verdict said "Can be submitted" while checks had not run; and
L11 passed after its Git listing failed.

## Environment files

Refused in `layout.read_bytes`, by the name asked for and by the name on disk,
and skipped by the fixed copy. A test records every file opened during three
report formats and `--fix-to`.

## What stays open

- **Names decide.** A secret in a file with an ordinary name is read like any
  text. A hard link to `.env` is not recognised.
- **Masking works by shape and context.** A secret with no known shape, after an
  unusual word or flag (a short one such as `-p`), can still appear in a command
  shown by B01 or B03.
- **Templates are not scanned,** so a real secret in `.env.example` is not
  reported as a credential; the template itself is a warning.
- **`--out --replace`** can replace a file in the repository outside the plugin
  folder, because you name it.
- **Large files** are read whole into memory.
- **Git installed inside the checked folder** (checking a home folder or drive
  root) is not used; Git-dependent checks then show as not_checked.
