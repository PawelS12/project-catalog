# Project catalog

[![version](https://img.shields.io/badge/version-0.0.0-blue)](CHANGELOG.md)

Catalog of my GitHub repositories, grouped by category, with their current versions.

<!-- catalog:start -->
_No repositories yet._
<!-- catalog:end -->

## How it works

The tables above are generated: [catalog.toml](catalog.toml) lists the repositories by hand (category, status, page), and [tools/catalog.py](tools/catalog.py) adds their description, visibility, language and latest release from GitHub. Each project with a page in [projects/](projects/) has a hand-written About section below its generated summary. See [docs/architecture.md](docs/architecture.md).

```bash
python tools/catalog.py update   # fetch from GitHub with the logged-in gh, then render
python tools/catalog.py render   # render from catalog.toml and catalog.json only (offline)
python tools/catalog.py check    # fail if the rendered files are out of date (CI)
```

`update` uses the GitHub CLI (`gh auth login`), so it sees private repositories without a token in the repository. It warns about repositories on GitHub that `catalog.toml` does not list.

## Tests

```bash
python -m unittest discover -s tests
```
