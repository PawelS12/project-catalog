<!-- catalog:start -->
# dev-workflow

| | |
|---|---|
| Repository | [PawelS12/dev-workflow](https://github.com/PawelS12/dev-workflow) (public) |
| Description | Shared release tooling for my projects: Git workflow conventions, changelog by pull request, SemVer tags and reusable GitHub Actions. |
| Category | Tools |
| Status | active |
| Language | Python |
| Years | 2026–now |
| Version | [1.2.0](https://github.com/PawelS12/dev-workflow/releases/tag/v1.2.0) (2026-12-22) |
| Latest release | _1 pull request · 1 commit · 1 day (2026-12-22)_ |

[Back to the catalog](../README.md)
<!-- catalog:end -->

## About

The tooling all my projects share. It defines one set of Git conventions (branches, Conventional Commits, merge commits, changelog fragments) and provides `dev.py`, a command line that checks branches, sets a project up from a language preset, applies the GitHub settings and prepares releases. Reusable GitHub Actions workflows lint pull requests, build and test, and publish GitHub Releases; the changelog lists every merged pull request with statistics for each version. A Claude Code plugin runs the release and adoption steps with an AI agent that asks before every push. Projects call its workflows at `@v1` and run `dev.py` from a clone next to them.
