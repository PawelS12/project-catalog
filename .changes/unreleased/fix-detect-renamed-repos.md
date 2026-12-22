---
type: fix
---
`catalog.py update` stops when a listed repository was renamed on GitHub and says which name to put in `catalog.toml`; before, GitHub's redirect from the old name hid the rename. `render` warns and `check` fails about a page in `projects/` that belongs to no repository with `page = true`, such as the page left behind by a rename.
