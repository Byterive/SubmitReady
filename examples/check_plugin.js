// Calls SubmitReady from Node.js and reads its JSON. usage: node check_plugin.js PLUGIN_FOLDER
// Set SUBMITREADY_PYZ to use a single-file build instead of the installed command.
"use strict";
const { spawnSync } = require("node:child_process");

const pyz = process.env.SUBMITREADY_PYZ;
const program = pyz ? process.env.PYTHON || "python" : "submitready";
const args = (pyz ? [pyz] : []).concat("check", process.argv[2] || ".", "--format", "json");
// An argument list, not a shell string: the folder name is never read as a command.
const run = spawnSync(program, args, { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
if (run.error || !run.stdout) {
  console.error(run.error ? run.error.message : run.stderr);
  process.exit(3);
}
const report = JSON.parse(run.stdout);
if (report.exit_code === 3) {
  console.error(report.error);
} else {
  for (const f of report.findings) {
    console.log(f.id, f.severity, f.path || "-", "-", f.detail);
  }
  console.log("technical verdict:", report.technical_verdict);
  console.log("publishing eligibility:", report.eligibility.status);
}
process.exit(report.exit_code);
