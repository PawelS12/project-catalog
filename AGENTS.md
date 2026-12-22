# AGENTS.md

Instructions for AI agents working on project-catalog.

## Workflow

Follow @.dev-workflow/workflow.md (branches, commits, changelog fragments, releases, rules for agents). That file is managed by [dev-workflow](https://github.com/PawelS12/dev-workflow): do not edit it, `dev.py sync` refreshes it.

- dev-workflow tools: `python ../dev-workflow/tools/dev.py <command>`, e.g. `check`, `release --dry-run`.
- Before committing, run `python ../dev-workflow/tools/dev.py check` and the tests.

## Build and test

There is no build step. Tests (Python standard library, 3.11+) and the check CI runs:

```bash
python -m unittest discover -s tests
python tools/catalog.py check
```

## This project

A public catalog of the owner's GitHub repositories in one table (active first, then finished; the most recent first within each), with category, visibility, version, language, years and status. Private repositories are listed on purpose (their names and descriptions are public here); their links work only for the owner.

- `catalog.toml` is edited by hand: repository, category, status (`active` / `finished`, set by the owner) and whether it has a page in `projects/`.
- `tools/catalog.py` fills the generated blocks of `README.md` and `projects/*.md` from GitHub through the owner's logged-in `gh`; text outside the generated blocks is written by hand. It never stores a token.
- After editing `catalog.toml` run `python tools/catalog.py update` (or `render` to skip GitHub) and commit `catalog.json`, `README.md` and `projects/` with it; never edit the generated blocks by hand.
- Updating the catalog content (a new version, a new repository) is a `docs:` change and leads to no release; only changes to the generator or the format are `feat` or `fix`.
