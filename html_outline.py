"""Extract deterministic heading outlines and link inventories from HTML."""
from __future__ import annotations

import argparse
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, TextIO

__version__ = "0.1.0"


class Extractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.headings: list[dict[str, Any]] = []
        self.links: list[str] = []
        self._level: int | None = None
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if len(tag) == 2 and tag[0] == "h" and tag[1] in "123456":
            self._level, self._parts = int(tag[1]), []
        elif tag == "a":
            href = dict(attrs).get("href")
            if href is not None:
                self.links.append(href)

    def handle_data(self, data: str) -> None:
        if self._level is not None:
            self._parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if self._level is not None and tag == f"h{self._level}":
            text = " ".join("".join(self._parts).split())
            self.headings.append({"level": self._level, "text": text})
            self._level, self._parts = None, []


def extract(source: TextIO) -> dict[str, Any]:
    parser = Extractor()
    for chunk in iter(lambda: source.read(65536), ""):
        parser.feed(chunk)
    parser.close()
    return {"headings": parser.headings, "links": sorted(set(parser.links))}


def render(result: dict[str, Any], output_format: str) -> str:
    if output_format == "json":
        return json.dumps(result, sort_keys=True)
    lines = ["headings:"]
    lines.extend(f"{'  ' * (item['level'] - 1)}{item['text']}" for item in result["headings"])
    lines.append("links:")
    lines.extend(f"  {link}" for link in result["links"])
    return "\n".join(lines)


def main(argv: list[str] | None = None, stdin: TextIO | None = None, stdout: TextIO | None = None, stderr: TextIO | None = None) -> int:
    parser = argparse.ArgumentParser(prog="html-outline", description="Extract headings and links from HTML.")
    parser.add_argument("input", nargs="?", default="-", help="HTML file, or - for standard input")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)
    out, err = stdout or sys.stdout, stderr or sys.stderr
    source: TextIO | None = None
    close = False
    try:
        if args.input == "-":
            source = stdin or sys.stdin
        else:
            source = Path(args.input).open(encoding="utf-8")
            close = True
        result = extract(source)
    except (OSError, UnicodeError) as error:
        print(f"error: cannot read {args.input}: {error}", file=err)
        return 2
    finally:
        if close and source is not None:
            source.close()
    print(render(result, args.format), file=out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
