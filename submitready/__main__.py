"""python -m submitready. The installed "submitready" command is the safer way in."""
import os
import sys

sys.dont_write_bytecode = True


def _same(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


# "python -m" puts the current folder first on the module path. Unless this package came from
# that folder, drop it before anything else is imported, so that a json.py or argparse.py in
# the folder being checked is never imported.
if sys.path and _same(sys.path[0] or os.curdir, os.curdir) and \
        not _same(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.curdir):
    del sys.path[0]

from submitready.cli import main  # noqa: E402

sys.exit(main())
