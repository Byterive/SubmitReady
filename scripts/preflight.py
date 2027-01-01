#!/usr/bin/env python3
"""Runs SubmitReady from this folder without installing it: python3 scripts/preflight.py PLUGIN_FOLDER.

The code is in the submitready package next to this folder. Run with --help for the options.
"""
import os
import sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the installed plugin
# First on the path, so that an installed or stray submitready never replaces this one.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from submitready.cli import legacy_main as main, load_rules  # noqa: E402,F401

if __name__ == "__main__":
    sys.exit(main())
