# Privacy

SubmitReady runs on your own computer and sends nothing anywhere.

- **What it reads:** the files in the plugin folder you ask it to check, and the
  `.gitattributes` files in the folders above it up to the repository root. If the
  folder is a Git checkout, it runs `git ls-files` and `git rev-parse` there to
  list the files Git would commit.
- **What it never reads:** environment files, such as `.env`, and their
  templates. It lists them by name and does not open or copy them.
- **What it writes:** only what you ask for: a report file (`--out`) or a fixed copy
  in a new folder (`--fix-to`). It refuses to write inside the plugin it checks,
  over an existing file (unless you pass `--replace` for a report), or through a
  link.
- **What it sends:** nothing. The scripts import no network modules and run no
  package installs.
- **Credentials:** when it finds something that looks like a credential, the report
  shows only the first four characters and the length.

Claude may read the report you get back, as it reads anything else in your
conversation. Questions: open an issue at https://github.com/Byterive/submitready/issues.
