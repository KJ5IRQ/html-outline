# html-outline

A dependency-free, read-only CLI that extracts normalized HTML headings and a sorted, de-duplicated anchor-target inventory.

Requires Python 3.11 or later.

```sh
python3 -m pip install .
html-outline page.html
html-outline page.html --format json
curl -s https://example.com | html-outline -
```

It streams input, accepts a file or standard input, and returns `0` on success or `2` when input cannot be read. Text output indents headings by level; JSON output contains deterministic `headings` and `links` arrays. The command never modifies the input.
