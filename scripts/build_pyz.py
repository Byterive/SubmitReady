#!/usr/bin/env python3
"""Builds submitready.pyz, one file that runs with any Python 3.11 or later and needs no install.

    python3 scripts/build_pyz.py dist/submitready.pyz
"""
import os
import shutil
import sys
import tempfile
import zipapp

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# zipapp's own "main" option drops the exit code, which callers depend on.
MAIN = "import sys\n\nfrom submitready.cli import main\n\nsys.exit(main())\n"


def build(target):
    target = os.path.abspath(target)
    if os.path.lexists(target):
        raise SystemExit("%s already exists; choose a new file" % target)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for folder, _, files in os.walk(os.path.join(ROOT, "submitready")):
            for name in files:
                # Only the package's own code and schema: never notes, caches or anything else.
                if not name.endswith((".py", ".json")) or name == "__main__.py":
                    continue
                source = os.path.join(folder, name)
                copy = os.path.join(tmp, os.path.relpath(source, ROOT))
                os.makedirs(os.path.dirname(copy), exist_ok=True)
                shutil.copyfile(source, copy)
        with open(os.path.join(tmp, "__main__.py"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(MAIN)
        zipapp.create_archive(tmp, target, interpreter="/usr/bin/env python3")
    return target


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        print("usage: build_pyz.py NEW_FILE.pyz", file=sys.stderr)
        sys.exit(3)
    print(build(sys.argv[1]))
