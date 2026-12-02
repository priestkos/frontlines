"""Tests for parser-based HTML stripping (CodeQL py/bad-tag-filter bypass cases)."""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
from html_strip import html_without_script_style, plain_text_from_html  # noqa: E402
from md2blocks import parse, slug  # noqa: E402


class HtmlStripBypass(unittest.TestCase):
    def test_removes_uppercase_script(self):
        raw = '<p ok</p><SCRIPT>alert(1)</SCRIPT><p still</p>'
        self.assertNotIn("alert", html_without_script_style(raw).lower())
        self.assertIn("still", html_without_script_style(raw))

    def test_removes_script_close_with_trailing_space(self):
        raw = "<script>x</script >\n<p>y</p>"
        out = html_without_script_style(raw)
        self.assertNotIn("x", out)
        self.assertIn("y", out)

    def test_removes_style_split_across_lines(self):
        raw = "<style\n>\nbody{color:red}\n</style\n>\n<span>z</span>"
        out = html_without_script_style(raw)
        self.assertNotIn("color", out)
        self.assertIn("z", out)

    def test_plain_text_ignores_comment_and_malformed_tag_noise(self):
        html = "<!-- keep --><strong>Title</strong> &amp; <em>x</em>"
        self.assertEqual(plain_text_from_html(html), "Title & x")

    def test_slug_unchanged_for_normal_headings(self):
        blocks, _ = parse("## Cheng (*cheng* / *ch'i*) & `x`\n")
        self.assertEqual(blocks[0]["text"], "Cheng (cheng / ch'i) & x")
        self.assertEqual(slug(blocks[0]["html"]), "cheng-cheng-ch-i-x")


if __name__ == "__main__":
    unittest.main()