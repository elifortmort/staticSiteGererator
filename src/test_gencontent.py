import unittest
from gencontent import extract_title

class TestGenContent(unittest.TestCase):
    def test_normal_h1(self):
        md = "# headline\nsomething else"

        title = extract_title(md)
        self.assertEqual(title, "headline")

    def test_h1_with_space(self):
        md = "#    headline    \nsomething else"

        title = extract_title(md)
        self.assertEqual(title, "headline")

    def test_md_with_content_before_h1(self):
        md = "something else\n# headline"

        title = extract_title(md)
        self.assertEqual(title, "headline")

    def test_md_with_only_h2(self):
        md = "## headline\nsomething else"

        with self.assertRaises(Exception):
            extract_title(md)

if __name__ == "__main__":
    unittest.main()