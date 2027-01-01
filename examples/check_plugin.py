"""Calls SubmitReady's Python API. usage: python check_plugin.py PLUGIN_FOLDER

Needs the submitready package: installed, or its folder on PYTHONPATH.
"""
import sys

import submitready

try:
    report = submitready.check(sys.argv[1] if len(sys.argv) > 1 else ".")
except submitready.InputError as exc:
    print(exc, file=sys.stderr)
    sys.exit(exc.exit_code)

for finding in report.findings:
    print(finding["id"], finding["severity"], finding["path"] or "-", "-", finding["detail"])
print("technical verdict:", report.technical_verdict)
print("publishing eligibility:", report.data["eligibility"]["status"])
sys.exit(report.exit_code)
