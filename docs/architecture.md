# Architecture

The catalog is a README generated from a hand-edited list and data fetched from GitHub. Generation is split from fetching, so CI can check the result without access to the private repositories.

## Components

```mermaid
flowchart LR
    toml["catalog.toml<br/>(by hand: category, status, page)"] --> render
    gh["GitHub API<br/>(gh of the owner)"] -->|update| json["catalog.json<br/>(description, visibility,<br/>language, latest release)"]
    json --> render["tools/catalog.py render"]
    render --> readme["README.md<br/>(table between markers)"]
    render --> pages["projects/&lt;repo&gt;.md<br/>(summary + About by hand)"]
    render -.->|check: same result?| ci["CI"]
```

- **`update`** reads `catalog.toml`, asks GitHub through the owner's logged-in `gh` for each repository and its latest Release, saves the answers in `catalog.json` and renders. It also lists the owner's repositories that `catalog.toml` neither lists nor ignores. It stops when a listed repository was deleted, or renamed: GitHub still answers for the old name, but with the new one in the data.
- **`render`** builds the files from `catalog.toml` and `catalog.json` only. It replaces the text between `<!-- catalog:start -->` and `<!-- catalog:end -->` and keeps everything else, so the introduction of the README and the About sections of the pages are written by hand. A page that does not exist yet is created with an About placeholder. The README gets one table: active repositories first, then finished ones, each group ordered by the categories in `catalog.toml` and then by the order of the entries, so coursework, the last category, ends the table.
- **`check`** renders in memory and fails when a file differs, so a `catalog.toml` change without a render, or a hand edit inside a generated block, or a page in `projects/` that belongs to no repository with `page = true` (left behind by a rename), fails CI. It needs no network: the `GITHUB_TOKEN` of CI cannot read private repositories.
- **Years** come from the creation date of the repository and the date of the last commit on its default branch (`commits?per_page=1`); an active repository runs to `now`.
- **Versions** come from the latest GitHub Release; the statistics line of a page is the first `_N pull requests · ..._` line of the release notes that dev-workflow writes.

## Repository layout

```
project-catalog/
├── catalog.toml          the repositories, by hand
├── catalog.json          data fetched by update (generated)
├── README.md             introduction by hand, table generated
├── projects/             one page per project with page = true
├── tools/catalog.py      update, render, check (Python standard library)
├── tests/                unit tests
└── docs/                 architecture and ADRs
```
