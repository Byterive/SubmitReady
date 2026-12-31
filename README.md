# SubmitReady

SubmitReady checks a Claude plugin against the Claude plugin directory's submission rules before you submit it, and gives you a findings table with a fix step for each finding. It is being built in stages, one pull request per stage. This stage adds the folder layout, the safe writer that every later output goes through, and the code that lists and reads a plugin's files without following links. Nothing is published to the directory yet.

## What it runs, reads and writes

Everything runs on your computer and nothing is sent anywhere. These scripts import no network modules and install nothing.

- **scripts/layout.py:** lists the plugin's files (with `git ls-files` in a Git checkout) and reads them without following links out of the folder.
- **scripts/safe_write.py:** every write goes to a temporary file and is renamed into place; it never writes inside the plugin being checked, over an input, or through a link.

## Tests

```bash
python3 -m unittest discover -s tests -t .
```

## Licence

MIT. See LICENSE.

*Independent project by Byterive. Not affiliated with or endorsed by Anthropic.* · [byterive.com](https://byterive.com)
