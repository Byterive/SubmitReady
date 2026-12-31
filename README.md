# SubmitReady

SubmitReady checks a Claude plugin against the Claude plugin directory's submission rules before you submit it, and gives you a findings table with a fix step for each finding. It is being built in stages, one pull request per stage. This stage adds the behaviour rules: hooks, local servers, package launchers and installs, credentials (masked in the report), network use the README doesn't mention, and code the scan can't read. Nothing is published to the directory yet.

## Try it

The checker needs Python 3.11 or later and uses only the standard library.

```bash
python3 scripts/preflight.py path/to/your-plugin --format text
python3 scripts/preflight.py --list-rules
```

Exit codes: 0 nothing blocks or holds, 1 a reviewer hold, 2 something blocks, stops validation or would be refused, 3 the folder could not be checked.

## What it runs, reads and writes

Everything runs on your computer and nothing is sent anywhere. These scripts import no network modules and install nothing.

- **scripts/preflight.py:** the command line. Finds the plugin folder, runs every rule and prints or writes the report.
- **scripts/engine.py:** the rule engine: rule ids, results, sources and the date each source was read.
- **scripts/layout.py:** lists the plugin's files (with `git ls-files` in a Git checkout) and reads them without following links out of the folder.
- **scripts/rules_layout.py:** layout, manifest, name, README, licence, icon and file rules.
- **scripts/rules_behaviour.py:** hooks, servers, launchers, installs, credentials, network and readable-code rules.
- **scripts/images.py:** reads image sizes and checks that images are whole files.
- **scripts/safe_write.py:** every write goes to a temporary file and is renamed into place; it never writes inside the plugin being checked, over an input, or through a link.

## Tests

```bash
python3 -m unittest discover -s tests -t .
```

## Licence

MIT. See LICENSE.

*Independent project by Byterive. Not affiliated with or endorsed by Anthropic.* · [byterive.com](https://byterive.com)
