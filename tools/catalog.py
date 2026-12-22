#!/usr/bin/env python3
"""The catalog of GitHub repositories: README.md and projects/*.md from catalog.toml and GitHub.

Commands:
  update   fetch the repositories from GitHub with the logged-in gh, save catalog.json and render
  render   render README.md and projects/*.md from catalog.toml and catalog.json (offline)
  check    fail when catalog.toml is invalid or the rendered files are out of date (offline, for CI)

Only the blocks between the catalog markers are generated; the text around them is written by hand.
Python 3.11+, standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_FILE = "catalog.toml"
SNAPSHOT_FILE = "catalog.json"
README_FILE = "README.md"
PAGES_DIR = "projects"
START = "<!-- catalog:start -->"
END = "<!-- catalog:end -->"
STATUSES = ("active", "finished")
REPO_KEYS = {"name", "category", "status", "page", "language"}
TOP_KEYS = {"owner", "categories", "ignore", "repo"}
STATS_RE = re.compile(r"^_\d+ pull requests? · [^\n]+_$", re.MULTILINE)  # dev-workflow's statistics line
ABOUT_PLACEHOLDER = "<!-- A few sentences about the project: what it does, how it is built, what comes next. -->"
NONE = "—"


class CatalogError(Exception):
    """A problem the user has to fix; printed without a traceback."""


@dataclass(frozen=True)
class Entry:
    name: str
    category: str
    status: str
    page: bool = False
    language: str | None = None  # overrides the language GitHub detects


@dataclass(frozen=True)
class Catalog:
    owner: str
    categories: list[str]
    entries: list[Entry]
    ignore: list[str]


# --------------------------------------------------------------------------- catalog.toml


def parse_catalog(text: str) -> Catalog:
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise CatalogError(f"{CATALOG_FILE}: {error}") from None
    problems = [f"unknown key '{key}'" for key in data if key not in TOP_KEYS]

    owner = data.get("owner")
    if not isinstance(owner, str) or not owner:
        problems.append("'owner' must be the GitHub account, e.g. owner = \"PawelS12\"")
    categories = data.get("categories", [])
    if not isinstance(categories, list) or not categories or not all(isinstance(c, str) and c for c in categories):
        problems.append("'categories' must be a non-empty list of names")
        categories = []
    elif len(set(categories)) != len(categories):
        problems.append("'categories' lists a name twice")
    ignore = data.get("ignore", [])
    if not isinstance(ignore, list) or not all(isinstance(name, str) for name in ignore):
        problems.append("'ignore' must be a list of repository names")
        ignore = []

    entries: list[Entry] = []
    for number, repo in enumerate(data.get("repo", []), start=1):
        where = f"repo #{number}"
        if not isinstance(repo, dict):
            problems.append(f"{where}: must be a [[repo]] table")
            continue
        name = repo.get("name")
        if isinstance(name, str) and name:
            where = f"repo '{name}'"
        else:
            problems.append(f"{where}: 'name' is required")
            continue
        problems += [f"{where}: unknown key '{key}'" for key in repo if key not in REPO_KEYS]
        category, status = repo.get("category"), repo.get("status")
        page, language = repo.get("page", False), repo.get("language")
        if category not in categories:
            problems.append(f"{where}: category must be one of {', '.join(categories) or '(none)'}")
        if status not in STATUSES:
            problems.append(f"{where}: status must be one of {', '.join(STATUSES)}")
        if not isinstance(page, bool):
            problems.append(f"{where}: page must be true or false")
        if language is not None and not (isinstance(language, str) and language):
            problems.append(f"{where}: language must be a name, e.g. \"R\"")
        if any(entry.name == name for entry in entries):
            problems.append(f"{where}: listed twice")
        if name in ignore:
            problems.append(f"{where}: also listed under 'ignore'")
        entries.append(Entry(name, str(category), str(status), page is True, language))

    if problems:
        raise CatalogError(f"{CATALOG_FILE}:\n" + "\n".join(f"  - {problem}" for problem in problems))
    return Catalog(owner, categories, entries, ignore)


def load_catalog(root: Path) -> Catalog:
    path = root / CATALOG_FILE
    if not path.is_file():
        raise CatalogError(f"{CATALOG_FILE} not found in {root}")
    return parse_catalog(path.read_text(encoding="utf-8"))


def load_snapshot(root: Path) -> dict:
    path = root / SNAPSHOT_FILE
    if not path.is_file():
        return {"fetched": None, "repos": {}}
    return json.loads(path.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- GitHub


def gh_api(endpoint: str, paginate: bool = False, jq: str | None = None) -> str | None:
    """GET a GitHub API endpoint with the logged-in gh; None when GitHub answers 404 (or 409: an empty repository)."""
    command = ["gh", "api", endpoint, *(["--paginate"] if paginate else []), *(["--jq", jq] if jq else [])]
    try:
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError:
        raise CatalogError("gh not found: install the GitHub CLI (https://cli.github.com) and run 'gh auth login'")
    if result.returncode != 0:
        if "HTTP 404" in result.stderr or "HTTP 409" in result.stderr:
            return None
        raise CatalogError(f"gh api {endpoint}: {result.stderr.strip()}")
    return result.stdout


def release_info(release: dict | None) -> dict | None:
    """Version, date, address and dev-workflow statistics line of a GitHub Release."""
    if not release:
        return None
    stats = STATS_RE.search((release.get("body") or "").replace("\r\n", "\n"))
    return {
        "version": release["tag_name"].removeprefix("v"),
        "date": (release.get("published_at") or "")[:10],
        "url": release["html_url"],
        "stats": stats[0] if stats else None,
    }


def fetch(catalog: Catalog) -> tuple[dict, list[str]]:
    """The GitHub data of every listed repository, and the account's repositories that are not listed."""
    repos, missing, renamed = {}, [], []
    for entry in catalog.entries:
        text = gh_api(f"repos/{catalog.owner}/{entry.name}")
        if text is None:
            missing.append(entry.name)
            continue
        repo = json.loads(text)
        if repo.get("name", entry.name) != entry.name:  # GitHub answers for the old name of a renamed repository
            renamed.append(f"'{entry.name}' is now '{repo['name']}'")
            continue
        release = gh_api(f"repos/{catalog.owner}/{entry.name}/releases/latest")
        last_commit = gh_api(f"repos/{catalog.owner}/{entry.name}/commits?per_page=1", jq=".[0].commit.committer.date")
        repos[entry.name] = {
            "description": repo.get("description") or "",
            "visibility": repo["visibility"],
            "language": repo.get("language") or "",
            "url": repo["html_url"],
            "created": (repo.get("created_at") or "")[:10],
            "last_commit": (last_commit or "").strip()[:10],
            "release": release_info(json.loads(release) if release else None),
        }
    problems = []
    if missing:
        problems.append("not found on GitHub (deleted?): " + ", ".join(missing))
    if renamed:
        problems.append(f"renamed on GitHub: {', '.join(renamed)}; change the name in {CATALOG_FILE} "
                        f"and rename its page in {PAGES_DIR}/, if it has one")
    if problems:
        raise CatalogError("\n".join(problems))
    owned = gh_api("user/repos?affiliation=owner&per_page=100", paginate=True,
                   jq=f'.[] | select(.owner.login == "{catalog.owner}") | .name') or ""
    listed = {entry.name for entry in catalog.entries} | set(catalog.ignore)
    return {"fetched": dt.date.today().isoformat(), "repos": repos}, sorted(set(owned.split()) - listed)


# --------------------------------------------------------------------------- rendering


def cell(text: str | None) -> str:
    """Text for one Markdown table cell: one line, pipes escaped, a dash when empty."""
    return " ".join((text or "").split()).replace("|", "\\|") or NONE


def version_cell(release: dict | None) -> str:
    return f"[{release['version']}]({release['url']})" if release else NONE


def years_cell(entry: Entry, repo: dict) -> str:
    """From the year the repository was created to now when it is active, else to the year of its last commit."""
    start = repo.get("created", "")[:4]
    if not start:
        return NONE
    end = "now" if entry.status == "active" else (repo.get("last_commit", "")[:4] or start)
    return start if end == start else f"{start}–{end}"


def repo_data(snapshot: dict, entry: Entry) -> dict:
    try:
        return snapshot["repos"][entry.name]
    except KeyError:
        raise CatalogError(f"no GitHub data for '{entry.name}' in {SNAPSHOT_FILE}: run update") from None


def table_order(catalog: Catalog, snapshot: dict) -> list[Entry]:
    """Active repositories first, newest created first; then finished ones, most recent last commit first."""
    def day(date: str) -> int:
        return dt.date.fromisoformat(date).toordinal() if date else 0

    def key(entry: Entry) -> tuple:
        repo = repo_data(snapshot, entry)
        created = repo.get("created", "")
        end = created if entry.status == "active" else repo.get("last_commit") or created
        return entry.status != "active", -day(end), -day(created)

    return sorted(catalog.entries, key=key)


def render_readme_block(catalog: Catalog, snapshot: dict) -> str:
    lines: list[str] = []
    for entry in table_order(catalog, snapshot):
        if not lines:
            lines = ["| Repository | Category | Description | Version | Language | Years | Visibility | Status |",
                     "|---|---|---|---|---|---|---|---|"]
        repo = repo_data(snapshot, entry)
        name = f"[{entry.name}]({repo['url']})"
        if entry.page:
            name += f" · [details]({PAGES_DIR}/{entry.name}.md)"
        lines.append(f"| {name} | {cell(entry.category)} | {cell(repo['description'])} | {version_cell(repo['release'])} | "
                     f"{cell(entry.language or repo['language'])} | {years_cell(entry, repo)} | {repo['visibility']} | "
                     f"{entry.status} |")
    if lines:
        lines.append("")
    if not lines:
        lines = ["_No repositories yet._", ""]
    if snapshot.get("fetched"):
        lines.append(f"_Data from GitHub, {snapshot['fetched']}. "
                     "Private repositories are listed too; their links work only for the owner._")
    return "\n".join(lines).rstrip("\n")


def render_page_block(catalog: Catalog, entry: Entry, repo: dict) -> str:
    release = repo["release"]
    rows = [
        ("Repository", f"[{catalog.owner}/{entry.name}]({repo['url']}) ({repo['visibility']})"),
        ("Description", cell(repo["description"])),
        ("Category", entry.category),
        ("Status", entry.status),
        ("Language", cell(entry.language or repo["language"])),
        ("Years", years_cell(entry, repo)),
        ("Version", f"{version_cell(release)} ({release['date']})" if release else "no release yet"),
    ]
    if release and release["stats"]:
        rows.append(("Latest release", release["stats"]))
    return "\n".join([f"# {entry.name}", "", "| | |", "|---|---|", *(f"| {key} | {value} |" for key, value in rows),
                      "", "[Back to the catalog](../README.md)"])


def replace_block(text: str, block: str, where: str) -> str:
    """Put block between the catalog markers of text, keeping everything around them."""
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise CatalogError(f"{where}: needs one '{START}' line followed by one '{END}' line")
    before, rest = text.split(START, 1)
    _, after = rest.split(END, 1)
    return f"{before}{START}\n{block}\n{END}{after}"


def new_page(block: str) -> str:
    return f"{START}\n{block}\n{END}\n\n## About\n\n{ABOUT_PLACEHOLDER}\n"


def rendered_files(root: Path, catalog: Catalog, snapshot: dict) -> dict[Path, str]:
    """The expected content of README.md and of every project page."""
    readme = root / README_FILE
    if not readme.is_file():
        raise CatalogError(f"{README_FILE} not found in {root}")
    files = {readme: replace_block(read_text(readme), render_readme_block(catalog, snapshot), README_FILE)}
    for entry in catalog.entries:
        if not entry.page:
            continue
        path = root / PAGES_DIR / f"{entry.name}.md"
        block = render_page_block(catalog, entry, repo_data(snapshot, entry))
        where = path.relative_to(root).as_posix()
        files[path] = replace_block(read_text(path), block, where) if path.is_file() else new_page(block)
    return files


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write(text)


def write_files(root: Path, files: dict[Path, str]) -> list[str]:
    changed = []
    for path, text in files.items():
        if not path.is_file() or read_text(path) != text:
            write_text(path, text)
            changed.append(path.relative_to(root).as_posix())
    return changed


def orphan_pages(root: Path, catalog: Catalog) -> list[str]:
    """Pages in projects/ that belong to no repository with page = true, e.g. after a rename."""
    folder = root / PAGES_DIR
    expected = {f"{entry.name}.md" for entry in catalog.entries if entry.page}
    if not folder.is_dir():
        return []
    return sorted(f"{PAGES_DIR}/{path.name}" for path in folder.glob("*.md") if path.name not in expected)


def placeholder_pages(root: Path, files: dict[Path, str]) -> list[str]:
    return [path.relative_to(root).as_posix() for path, text in files.items() if ABOUT_PLACEHOLDER in text]


# --------------------------------------------------------------------------- commands


def cmd_update(root: Path) -> int:
    catalog = load_catalog(root)
    snapshot, unlisted = fetch(catalog)
    write_text(root / SNAPSHOT_FILE, json.dumps(snapshot, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    for entry in catalog.entries:
        release = snapshot["repos"][entry.name]["release"]
        print(f"  {entry.name}: {release['version'] if release else 'no release'}")
    return finish_render(root, catalog, snapshot, unlisted)


def cmd_render(root: Path) -> int:
    catalog = load_catalog(root)
    return finish_render(root, catalog, load_snapshot(root), [])


def finish_render(root: Path, catalog: Catalog, snapshot: dict, unlisted: list[str]) -> int:
    files = rendered_files(root, catalog, snapshot)
    changed = write_files(root, files)
    print(f"Updated: {', '.join(changed)}" if changed else "Up to date.")
    for name in unlisted:
        print(f"Warning: '{name}' is on GitHub but not in {CATALOG_FILE}: add it, or list it under 'ignore'")
    for page in orphan_pages(root, catalog):
        print(f"Warning: {page} belongs to no repository with page = true: rename or delete it")
    for page in placeholder_pages(root, files):
        print(f"Note: {page} has no About text yet")
    return 0


def cmd_check(root: Path) -> int:
    catalog = load_catalog(root)
    files = rendered_files(root, catalog, load_snapshot(root))
    stale = [path.relative_to(root).as_posix() for path, text in files.items()
             if not path.is_file() or read_text(path) != text]
    orphans = orphan_pages(root, catalog)
    if stale:
        print(f"Out of date: {', '.join(stale)}. Run: python tools/catalog.py render "
              "(or update, to fetch from GitHub first)", file=sys.stderr)
    if orphans:
        print(f"No repository with page = true for: {', '.join(orphans)}; rename or delete them", file=sys.stderr)
    if stale or orphans:
        return 1
    print(f"OK: {len(catalog.entries)} repositories in {len(catalog.categories)} categories.")
    return 0


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="catalog.py", description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("update", "render", "check"))
    args = parser.parse_args(argv)
    try:
        return {"update": cmd_update, "render": cmd_render, "check": cmd_check}[args.command](root)
    except CatalogError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
