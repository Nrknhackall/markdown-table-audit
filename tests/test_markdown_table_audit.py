import unittest

from markdown_table_audit import audit, split_cells


class MarkdownTableTests(unittest.TestCase):
    def test_valid_table(self):
        self.assertEqual(audit("| A | B |\n| --- | :---: |\n| 1 | 2 |\n"), [])

    def test_row_width_mismatch(self):
        result = audit("| A | B |\n| --- | --- |\n| only-one |\n")
        self.assertTrue(any("row has 1 columns" in issue for issue in result))

    def test_separator_width_mismatch(self):
        result = audit("| A | B |\n| --- |\n| 1 | 2 |\n")
        self.assertTrue(any("separator has 1 columns" in issue for issue in result))

    def test_escaped_and_inline_code_pipes(self):
        self.assertEqual(split_cells(r"| left\|bar | `x|y` | z |"), [r"left\|bar", "`x|y`", "z"])

    def test_code_fence_is_ignored(self):
        text = "```md\n| A | B |\n| --- | --- |\n| one |\n```\n"
        self.assertTrue(any("no pipe table" in issue for issue in audit(text)))


if __name__ == "__main__":
    unittest.main()
