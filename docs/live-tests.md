# Live-test runbook: compare SubmitReady with the portal's Validate

SubmitReady copies the directory's checks from the published pages. The only way
to know it matches is to run the portal's **Validate** on the same commits and
compare. Validate only reads the repository: it doesn't submit anything, so you
can stop after the report.

## What you need

- A claude.ai account that can submit to the directory (the developer portal at
  https://claude.ai/directory/manage).
- Python 3.11 or later and Git on your computer.
- About 20 minutes.

## Which repositories

Use these three, because each one tests a different part of SubmitReady:

| Repository | Why | What SubmitReady said on 31 Dec 2026 |
| - | - | - |
| Byterive/game-craft-2d | A test file names the bundled icon path. Does the portal hold that? | Held for review: L24 for `tests/test_directory_check.py` |
| Byterive/kickoff | Tests hold AWS's published example key, and the command hooks are gone. | Ready; two warnings for the example key (B13) |
| Byterive/guidebook | A script uses the network and there is no `network.hosts` list. | Ready; one warning (B17) and one note (B15) |

If you have time, add Byterive/submitready itself once it is public.

## Steps for each repository

1. Note the commit you test: `git -C path/to/repo rev-parse --short HEAD`.
2. Run SubmitReady on a clean clone of that commit and keep the report:

   ```bash
   git clone https://github.com/Byterive/game-craft-2d /tmp/gc2d
   python3 scripts/preflight.py /tmp/gc2d --format md --out /tmp/gc2d-submitready.md
   ```

3. In the developer portal, select **Submit new**, then **Plugin bundle**.
4. On the **Source** step, enter the repository, the branch and the plugin path
   (leave the path empty when the plugin is at the root).
5. Select **Validate** and wait for the report.
6. Copy every finding: its title, its result (Blocking, Will be refused, Policy
   hold, Warning or Note) and the file it names. A screenshot works too.
7. Leave the form without selecting **Submit for review**, unless you mean to
   submit that plugin anyway.

## Compare

Fill one row per finding, from either report:

| Repository | Commit | Finding | Portal result | SubmitReady result | Same? |
| - | - | - | - | - | - |
| | | | | | |

Things to look for:

- A portal finding SubmitReady missed: that's a new rule to add.
- A SubmitReady finding the portal didn't raise: that rule is too strict, or the
  portal doesn't check it at Validate (some checks only run in the scan after you
  submit).
- A different result for the same finding, such as Warning against Policy hold.
- The two reported rules (command hooks and local MCP servers without Verified
  status). If you test a plugin that has either, note what the portal says,
  because the published checklist doesn't list them.

Send the filled table and the portal's report in the chat, and I'll update the
rules and tests to match, with the date you ran Validate as each rule's new
checked date.

## Read-only run on the five earlier plugins (31 Dec 2026)

These results predate rule L28. The portal blocked guidebook for restricted files; without
`--verified`, plugins with scripts now show as blocked.

SubmitReady ran read-only on clean clones of the public repositories. Nothing
was changed or pushed.

| Plugin | Version | Result | Findings |
| - | - | - | - |
| game-craft-2d | 0.2.1 | Held for review | L24: a test file names the bundled icon in code |
| idea2spec | 0.2.5 | Ready | L17 warning: no icon field in plugin.json |
| kickoff | 1.8.0 | Ready | B13 warnings: AWS's published example key in two test files |
| guidebook | 0.3.3 | Ready | B17 warning: README doesn't name `scripts/guidebook.cmd`; B15 note: no `network.hosts` |
| cachepulse | 0.1.59 | Ready | B17 warning: README doesn't name 16 mod scripts in `hooks/` |
