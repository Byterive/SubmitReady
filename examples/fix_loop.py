"""An outside project that uses SubmitReady: check, correct, check again until it passes.

usage: python fix_loop.py

It makes a faulty plugin in a temporary folder, so nothing of yours is touched. It runs the
"submitready" command, or the single-file build named by SUBMITREADY_PYZ, and reads only the JSON.
"""
import json
import os
import subprocess
import sys
import tempfile

PYZ = os.environ.get("SUBMITREADY_PYZ")
COMMAND = [sys.executable, PYZ] if PYZ else ["submitready"]
LICENCE = "MIT License\n\nCopyright (c) 2027 Example\n"
README = ("# Release notes\n\nThis plugin gives Claude one skill that writes short release notes from a list of "
          "changes pasted into the conversation. It keeps nothing and sends nothing anywhere. It was made by an "
          "example script to show how a build step can check a plugin, correct it and check it once more.\n")


def write(root, rel, text):
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def make_faulty_plugin(root):
    manifest = {"name": "release-notes-example", "version": "0.0.1", "author": {"name": "Example"}}
    write(root, ".claude-plugin/plugin.json", json.dumps(manifest))
    write(root, "skills/release-notes/SKILL.md",
          "---\nname: release-notes\ndescription: Write release notes.\n---\n\nWrite them.\n")
    write(root, "README.md", "Release notes.\n")  # too short
    write(root, ".DS_Store", "x")  # a macOS system file; there is no LICENSE either


def check(root, *more):
    run = subprocess.run(COMMAND + ["check", root, "--format", "json"] + list(more), capture_output=True,
                         encoding="utf-8")
    report = json.loads(run.stdout)
    if report["exit_code"] == 3:
        sys.exit("could not check: %s" % report["error"])
    return report


def set_description(root):
    path = os.path.join(root, ".claude-plugin", "plugin.json")
    with open(path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    manifest["description"] = "Writes short release notes from a list of changes."
    write(root, ".claude-plugin/plugin.json", json.dumps(manifest, indent=2) + "\n")


# This project's own corrections, by rule id.
CORRECTIONS = {
    "L15": lambda root: write(root, "README.md", README),
    "L16": lambda root: write(root, "LICENSE", LICENCE),
    "L22": set_description,
}


def main():
    with tempfile.TemporaryDirectory() as work:
        root = os.path.join(work, "plugin")
        make_faulty_plugin(root)
        for round_number in range(1, 5):
            report = check(root)
            wanted = [f for f in report["findings"] if f["severity"] != "note"]
            print("round %d: %s, exit %d, %d findings" % (
                round_number, report["technical_verdict"], report["exit_code"], len(report["findings"])))
            for f in report["findings"]:
                print("  %s  %-7s %s (automatic: %s)" % (f["id"], f["severity"], f["detail"],
                                                        f["remediation"]["automatic"]))
            ours = sorted({f["rule"] for f in wanted if f["rule"] in CORRECTIONS})
            automatic = [f for f in wanted if f["remediation"]["automatic"] == "yes"]
            if not ours and not automatic:
                break
            for rule in ours:
                print("  correcting %s" % rule)
                CORRECTIONS[rule](root)
            if automatic:
                print("  asking SubmitReady for a fixed copy")
                copy = os.path.join(work, "fixed-%d" % round_number)
                check(root, "--fix-to", copy)
                root = copy
        print("publishing eligibility: %s" % report["eligibility"]["status"])
        return report["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
