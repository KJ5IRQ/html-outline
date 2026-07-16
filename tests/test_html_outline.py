import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import html_outline as outline


class HtmlOutlineTests(unittest.TestCase):
    def setUp(self): self.temp = tempfile.TemporaryDirectory(); self.root = Path(self.temp.name)
    def tearDown(self): self.temp.cleanup()
    def invoke(self, path, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out): status = outline.main([str(path), *args], stdout=out, stderr=err)
        return status, out.getvalue(), err.getvalue()

    def test_json_extracts_normalized_headings_and_sorted_links(self):
        path = self.root / "page.html"
        path.write_text('<h1> Main <em>Title</em> </h1><a href="z">Z</a><h3>Third</h3><a href="a">A</a><a href="z">again</a>', encoding="utf-8")
        status, output, errors = self.invoke(path, "--format", "json")
        self.assertEqual((status, errors), (0, ""))
        self.assertEqual(json.loads(output), {"headings": [{"level": 1, "text": "Main Title"}, {"level": 3, "text": "Third"}], "links": ["a", "z"]})

    def test_text_stdin_and_missing_file(self):
        out, err = io.StringIO(), io.StringIO()
        status = outline.main(["-"], stdin=io.StringIO('<h2>Hello</h2><a href="x">x</a>'), stdout=out, stderr=err)
        self.assertEqual((status, err.getvalue(), out.getvalue()), (0, "", "headings:\n  Hello\nlinks:\n  x\n"))
        status, output, errors = self.invoke(self.root / "missing.html")
        self.assertEqual((status, output), (2, "")); self.assertIn("cannot read", errors)


if __name__ == "__main__": unittest.main()
