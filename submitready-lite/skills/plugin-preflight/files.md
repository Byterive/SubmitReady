# Files

## Without Verified status (Blocks)

Skip this section for a Verified organization. From a portal report, not the published checklist.

- Only Markdown, text, JSON, YAML and PNG, JPEG, GIF, WebP or ICO images are accepted. Any script or program file blocks, whatever its name, including web page, stylesheet and source code files.
- A file whose first line marks it as a script (a hash sign and an exclamation mark) blocks.
- Package manager lists and settings block, such as package.json, a requirements list, pyproject.toml or a lockfile. So do build files such as a Makefile, a Dockerfile or a compose file.
- Instruction files named CLAUDE or AGENTS (any capitals) block. Put instructions in skills.
- JSON settings inside a .claude folder, node_modules, and copies of skills, commands, agents or rules inside a .claude folder block.
- The .claude-plugin folder may hold plugin.json, a marketplace file and images only. No other folder of that name.
- Text files must be UTF-8 without null bytes.
- Files other than images must total at most 500 KiB.
- An SVG may only draw: no script, style, animation, link or embedded image.
- A license, a readme, .gitignore and the icon can stay.
- Any other file type: warn, and ask the person to check it.

## Everyone

| Check | Result |
|---|---|
| A top-level folder named bin | Blocks |
| macOS or Windows system files and folders | Blocks |
| Symbolic links, submodules, Git LFS pointers | Blocks |
| File names Windows can't keep, or names differing only by capitals | Validation stops |
| Folder names on the plugin path with characters other than letters, digits, dot, hyphen, underscore | Validation stops |
| Git attributes that leave out, rewrite or filter files | Validation stops |
| A file over 5 MiB, or a very large repository | Validation stops |
| A text file over 256 KiB, more than 512 files, or other binary files | Held for review |
| README missing, or under 40 words outside code blocks | Blocks |
| No licence file and no license field | Blocks |
| An image or font file whose name appears in code, commands, scripts or settings | Will be refused (Held with Verified status) |
| Minified or packed code | Held for review |

Sizes are often not visible to you. List any size check you couldn't confirm.
