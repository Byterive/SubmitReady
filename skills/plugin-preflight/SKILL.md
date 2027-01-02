---
name: plugin-preflight
description: Check a Claude plugin against the plugin directory's submission rules before it is submitted, and explain each finding with its fix. Use when someone asks whether a plugin is ready to submit, why the developer portal's Validate refused or held a plugin, or asks to fix a plugin for the directory.
---

# Plugin pre-flight check

Run SubmitReady's checker on the plugin folder, show the findings, and help fix
them. The checker only reads the plugin. It never changes the original folder.

## Steps

1. Find the plugin folder: the folder that holds `.claude-plugin/plugin.json`.
   A repository root works when it holds exactly one plugin. If the person names
   a repository that holds several plugins, ask which one to check.
2. Ask whether their organization has Verified status in the developer portal,
   unless they already said. Add `--verified` only when they say yes.
3. Run the check and read the Markdown report it prints:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/preflight.py" "PLUGIN_FOLDER" --format md
   ```

   Exit code 0 means nothing blocks or holds, 1 means a reviewer hold, 2 means
   something blocks, stops validation or would be refused, 3 means a usage error
   or that the folder could not be checked, and 4 means the check is incomplete.
4. Show the person the verdict line and the findings table as the report gives
   them. Group the fixes by file. Put findings marked Validation stops and Blocks
   first, because the portal won't take the plugin until those are fixed.
   If the report has a "Not checked" section, say so plainly: those checks did
   not run to the end, so they are not passes.
5. Offer a fixed copy only when the report has findings the copy can fix
   (system files, `.gitattributes` export or filter lines, a top-level `bin/`
   folder, a square icon that is not yet in `.claude-plugin/`, a hooks entry that
   names `hooks/hooks.json`). Write it to a new folder that does not exist yet,
   outside the plugin folder:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/preflight.py" "PLUGIN_FOLDER" --fix-to "NEW_FOLDER" --format md
   ```

   The report then lists each change and checks the copy again. Tell the person
   that the copy is for them to review and commit; nothing is pushed or submitted.
6. For every other finding, explain the fix from the report in plain words and
   offer to make that change in their repository if they want it.

## Things to keep straight

- Findings titled "provisional" or "unconfirmed" (B22 to B25, L33, L34) are warnings that rest on
  publisher reports or policy text. Say so; they don't block.
- Without Verified status the portal doesn't accept scripts, programs and some other files (L28).
  That comes from a portal report, not the published checklist, and SubmitReady checks only part of it.
- Holds from rules L31 and L32 are SubmitReady's own, not the directory's. Say so.
- An L35 and an L32 finding about the same missing file are one problem. Tell the user once, with one fix.
- Findings from rules L35, L36, B26 and B27 are things Claude Code itself will not load or run, not published directory restrictions. Say so.
- Environment files such as `.env` are never opened. Don't open one yourself to
  fill the gap; ask the person to check it.
- Credentials are masked in the report. Never print a full credential, and tell
  the person to revoke any real credential the report finds, because removing it
  from the files doesn't undo the leak.
- The report is a local copy of the directory's checks, read on the date it
  shows. The portal's Validate button has the final word, and the security scan
  that runs after submission is not covered. Suggest they run Validate in the
  developer portal before submitting.
- Command hooks and local MCP servers from organizations without Verified status
  are reported as blocking because plugin authors report the portal refusing
  them; the published checklist doesn't list that rule. Say so when it comes up.
- Don't submit, publish or push anything for the person. Those steps are theirs.
