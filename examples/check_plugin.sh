#!/bin/sh
# Stops a release step unless the plugin passes. usage: sh check_plugin.sh PLUGIN_FOLDER
# Set SUBMITREADY_PYZ to use a single-file build instead of the installed command.
submitready_run() {
    if [ -n "${SUBMITREADY_PYZ:-}" ]; then
        "${PYTHON:-python3}" "$SUBMITREADY_PYZ" "$@"
    else
        submitready "$@"
    fi
}

submitready_run check "${1:-.}" --format text
code=$?
case $code in
    0) echo "passed: the local checks found nothing that blocks or holds" ;;
    1) echo "stopped: something is held for a person to check" ;;
    2) echo "stopped: something blocks" ;;
    4) echo "stopped: a check could not run, so this is not a pass" ;;
    *) echo "stopped: nothing could be checked" ;;
esac
exit "$code"
