"""Tests for tools/catalog.py (standard library only): python -m unittest discover -s tests"""

import contextlib
import io
import json
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import catalog  # noqa: E402

CATALOG = """\
owner = "someone"
categories = ["Tools", "Projects", "Coursework"]
ignore = ["project-catalog"]

[[repo]]
name = "tool"
category = "Tools"
status = "active"
page = true

[[repo]]
name = "app"
category = "Projects"
status = "finished"
language = "R"
"""

README = """\
# Catalog

Intro written by hand.

<!-- catalog:start -->
old content
<!-- catalog:end -->

## How it works

Also by hand.
"""

RELEASE_BODY = ("## [1.2.0] - 2026-12-20\r\n\r\n_3 pull requests · 7 commits · 2 days (2026-12-19 → 2026-12-20)_\r\n\r\n"
                "### Features (feat)\r\n\r\n- Something.\r\n")


class FakeGitHub:
    """Answers catalog.gh_api from a dictionary of endpoints; missing endpoints are 404."""

    def __init__(self, answers: dict[str, object], owned: list[str]):
        self.answers = answers
        self.owned = owned
        self.calls: list[str] = []

    def __call__(self, endpoint: str, paginate: bool = False, jq: str | None = None):
        self.calls.append(endpoint)
        if endpoint.startswith("user/repos"):
            return "\n".join(self.owned) + "\n"
        answer = self.answers.get(endpoint)
        if answer is None or isinstance(answer, str):  # a string is the output of a --jq filter
            return answer
        return json.dumps(answer)


def github(owned=("tool", "app", "project-catalog")) -> FakeGitHub:
    return FakeGitHub({
        "repos/someone/tool": {"name": "tool", "description": "Shared | tooling", "visibility": "public", "language": "Python",
                               "html_url": "https://github.com/someone/tool", "created_at": "2025-11-30T10:00:00Z"},
        "repos/someone/tool/commits?per_page=1": "2026-12-22T17:00:00Z\n",
        "repos/someone/tool/releases/latest": {"tag_name": "v1.2.0", "published_at": "2026-12-20T17:49:45Z",
                                               "html_url": "https://github.com/someone/tool/releases/tag/v1.2.0",
                                               "body": RELEASE_BODY},
        "repos/someone/app": {"name": "app", "description": None, "visibility": "private", "language": None,
                              "html_url": "https://github.com/someone/app", "created_at": "2024-10-03T08:00:00Z"},
        "repos/someone/app/commits?per_page=1": "2025-03-05T12:00:00Z\n",
    }, list(owned))


class ParseTest(unittest.TestCase):
    def test_valid(self):
        result = catalog.parse_catalog(CATALOG)
        self.assertEqual(result.owner, "someone")
        self.assertEqual([entry.name for entry in result.entries], ["tool", "app"])
        self.assertEqual(result.entries[0], catalog.Entry("tool", "Tools", "active", True, None))
        self.assertEqual(result.entries[1].language, "R")

    def test_empty_catalog(self):
        result = catalog.parse_catalog('owner = "someone"\ncategories = ["Tools"]\n')
        self.assertEqual((result.entries, result.ignore), ([], []))

    def test_problems_are_listed_together(self):
        text = textwrap.dedent("""\
            owner = "someone"
            categories = ["Tools"]
            ignore = ["tool"]
            colour = "blue"

            [[repo]]
            name = "tool"
            category = "Games"
            status = "done"
            page = "yes"
            stars = 3

            [[repo]]
            name = "tool"
            category = "Tools"
            status = "active"

            [[repo]]
            category = "Tools"
            """)
        with self.assertRaises(catalog.CatalogError) as context:
            catalog.parse_catalog(text)
        message = str(context.exception)
        for expected in ("unknown key 'colour'", "repo 'tool': unknown key 'stars'", "category must be one of Tools",
                         "status must be one of active, finished", "page must be true or false", "listed twice",
                         "also listed under 'ignore'", "repo #3: 'name' is required"):
            self.assertIn(expected, message)

    def test_missing_owner_and_bad_toml(self):
        with self.assertRaises(catalog.CatalogError) as context:
            catalog.parse_catalog('categories = ["Tools"]\n')
        self.assertIn("'owner'", str(context.exception))
        with self.assertRaises(catalog.CatalogError):
            catalog.parse_catalog("owner = \n")


class RenderTest(unittest.TestCase):
    def setUp(self):
        self.catalog = catalog.parse_catalog(CATALOG)
        with mock.patch.object(catalog, "gh_api", github()):
            self.snapshot, self.unlisted = catalog.fetch(self.catalog)
        self.snapshot["fetched"] = "2026-12-21"

    def test_fetch(self):
        self.assertEqual(self.unlisted, [])  # project-catalog is ignored
        tool = self.snapshot["repos"]["tool"]
        self.assertEqual(tool["release"], {
            "version": "1.2.0", "date": "2026-12-20", "url": "https://github.com/someone/tool/releases/tag/v1.2.0",
            "stats": "_3 pull requests · 7 commits · 2 days (2026-12-19 → 2026-12-20)_"})
        self.assertEqual(self.snapshot["repos"]["app"], {
            "description": "", "visibility": "private", "language": "", "url": "https://github.com/someone/app",
            "created": "2024-10-03", "last_commit": "2025-03-05", "release": None})
        self.assertEqual((tool["created"], tool["last_commit"]), ("2025-11-30", "2026-12-22"))

    def test_fetch_reports_unlisted_and_missing(self):
        with mock.patch.object(catalog, "gh_api", github(owned=("tool", "app", "new-repo", "project-catalog"))):
            _, unlisted = catalog.fetch(self.catalog)
        self.assertEqual(unlisted, ["new-repo"])
        fake = github()
        del fake.answers["repos/someone/app"]
        with mock.patch.object(catalog, "gh_api", fake), self.assertRaises(catalog.CatalogError) as context:
            catalog.fetch(self.catalog)
        self.assertIn("not found on GitHub (deleted?): app", str(context.exception))

    def test_fetch_reports_renamed(self):
        fake = github()
        fake.answers["repos/someone/app"] = {**fake.answers["repos/someone/app"], "name": "new-app",
                                             "html_url": "https://github.com/someone/new-app"}
        with mock.patch.object(catalog, "gh_api", fake), self.assertRaises(catalog.CatalogError) as context:
            catalog.fetch(self.catalog)
        self.assertIn("renamed on GitHub: 'app' is now 'new-app'; change the name in catalog.toml",
                      str(context.exception))

    def test_readme_block(self):
        self.assertEqual(catalog.render_readme_block(self.catalog, self.snapshot), textwrap.dedent("""\
            | Repository | Category | Description | Version | Language | Years | Visibility | Status |
            |---|---|---|---|---|---|---|---|
            | [tool](https://github.com/someone/tool) · [details](projects/tool.md) | Tools | Shared \\| tooling | [1.2.0](https://github.com/someone/tool/releases/tag/v1.2.0) | Python | 2025–now | public | active |
            | [app](https://github.com/someone/app) | Projects | — | — | R | 2024–2025 | private | finished |

            _Data from GitHub, 2026-12-21. Private repositories are listed too; their links work only for the owner._"""))

    def test_years(self):
        active = catalog.Entry("x", "Tools", "active", False)
        finished = catalog.Entry("x", "Tools", "finished", False)
        for entry, repo, expected in (
                (active, {"created": "2026-11-30", "last_commit": "2026-12-22"}, "2026–now"),
                (finished, {"created": "2023-11-09", "last_commit": "2024-02-19"}, "2023–2024"),
                (finished, {"created": "2023-11-09", "last_commit": "2023-11-09"}, "2023"),
                (finished, {"created": "2023-11-09", "last_commit": ""}, "2023"),  # empty repository
                (finished, {}, "—")):  # snapshot from before the column
            self.assertEqual(catalog.years_cell(entry, repo), expected)

    def test_table_order(self):
        rows = (("tool", "active", "2026-11-30", "2026-12-22"), ("old-app", "finished", "2023-11-09", "2024-02-19"),
                ("app", "active", "2025-06-01", "2025-10-09"), ("course", "finished", "2025-03-04", "2025-05-27"),
                ("thesis", "finished", "2025-10-14", "2026-12-22"), ("empty", "finished", "2024-07-06", ""),
                ("old-course", "finished", "2023-11-09", "2024-02-19"))
        entries = [catalog.Entry(name, "Tools", status, False) for name, status, _, _ in rows]
        snapshot = {"repos": {name: {"created": created, "last_commit": last} for name, _, created, last in rows}}
        order = catalog.table_order(catalog.Catalog("someone", ["Tools"], entries, []), snapshot)
        # finished: by the last commit (an empty repository by its creation), then by creation, then as listed
        self.assertEqual([entry.name for entry in order],
                         ["tool", "app", "thesis", "course", "empty", "old-app", "old-course"])

    def test_page_block(self):
        tool = self.catalog.entries[0]
        block = catalog.render_page_block(self.catalog, tool, self.snapshot["repos"]["tool"])
        self.assertTrue(block.startswith("# tool\n\n| | |\n|---|---|\n"
                                         "| Repository | [someone/tool](https://github.com/someone/tool) (public) |\n"))
        self.assertIn("| Version | [1.2.0](https://github.com/someone/tool/releases/tag/v1.2.0) (2026-12-20) |", block)
        self.assertIn("| Latest release | _3 pull requests · 7 commits · 2 days (2026-12-19 → 2026-12-20)_ |", block)
        self.assertIn("| Years | 2025–now |", block)
        app = catalog.Entry("app", "Projects", "finished", True)
        self.assertIn("| Version | no release yet |", catalog.render_page_block(self.catalog, app,
                                                                              self.snapshot["repos"]["app"]))

    def test_replace_block(self):
        text = catalog.replace_block(README, "new", "README.md")
        self.assertEqual(text, README.replace("old content", "new"))
        for broken in ("no markers", f"{catalog.END}\n{catalog.START}\n", f"{catalog.START}\n{catalog.START}\n{catalog.END}"):
            with self.assertRaises(catalog.CatalogError):
                catalog.replace_block(broken, "new", "README.md")

    def test_missing_data(self):
        del self.snapshot["repos"]["app"]
        with self.assertRaises(catalog.CatalogError) as context:
            catalog.render_readme_block(self.catalog, self.snapshot)
        self.assertIn("run update", str(context.exception))


class CommandTest(unittest.TestCase):
    """update, render and check on a temporary catalog repository."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / catalog.CATALOG_FILE).write_text(CATALOG, encoding="utf-8")
        (self.root / catalog.README_FILE).write_text(README, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_command(self, command: str, fake: FakeGitHub | None = None) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch.object(catalog, "gh_api", fake or github()):
            code = catalog.main([command], root=self.root)
        return code, out.getvalue(), err.getvalue()

    def test_update_render_check(self):
        code, _, err = self.run_command("check")
        self.assertEqual(code, 1)  # no GitHub data yet
        self.assertIn("run update", err)

        code, out, err = self.run_command("update", github(owned=("tool", "app", "extra")))
        self.assertEqual(code, 0, err)
        self.assertIn("tool: 1.2.0", out)
        self.assertIn("Warning: 'extra' is on GitHub but not in catalog.toml", out)
        self.assertIn("Note: projects/tool.md has no About text yet", out)
        readme = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith("# Catalog\n\nIntro written by hand.\n\n<!-- catalog:start -->\n| Repository | Category |"))
        self.assertTrue(readme.endswith("<!-- catalog:end -->\n\n## How it works\n\nAlso by hand.\n"))
        page = (self.root / "projects" / "tool.md").read_text(encoding="utf-8")
        self.assertIn("## About\n\n" + catalog.ABOUT_PLACEHOLDER, page)
        self.assertFalse((self.root / "projects" / "app.md").exists())  # no page = true
        snapshot = json.loads((self.root / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(snapshot["repos"]), ["app", "tool"])

        self.assertEqual(self.run_command("check")[0], 0)

        # the About text written by hand survives a render; a status change needs a render
        (self.root / "projects" / "tool.md").write_text(page.replace(catalog.ABOUT_PLACEHOLDER, "My tool."),
                                                       encoding="utf-8")
        (self.root / "catalog.toml").write_text(CATALOG.replace('"finished"', '"active"'), encoding="utf-8")
        code, _, err = self.run_command("check")
        self.assertEqual(code, 1)
        self.assertIn("Out of date: README.md", err)
        code, out, _ = self.run_command("render")
        self.assertEqual(code, 0)
        self.assertIn("Updated: README.md", out)
        self.assertIn("My tool.", (self.root / "projects" / "tool.md").read_text(encoding="utf-8"))
        self.assertEqual(self.run_command("check")[0], 0)
        self.assertIn("Up to date.", self.run_command("render")[1])

        # a page left behind, e.g. after a rename, fails the check
        (self.root / "projects" / "old-name.md").write_text("# old-name\n", encoding="utf-8")
        self.assertIn("Warning: projects/old-name.md belongs to no repository with page = true",
                      self.run_command("render")[1])
        code, _, err = self.run_command("check")
        self.assertEqual(code, 1)
        self.assertIn("No repository with page = true for: projects/old-name.md", err)

    def test_errors_are_reported(self):
        (self.root / catalog.README_FILE).write_text("# No markers\n", encoding="utf-8")
        code, _, err = self.run_command("update")
        self.assertEqual(code, 1)
        self.assertIn("README.md: needs one '<!-- catalog:start -->'", err)


if __name__ == "__main__":
    unittest.main()
