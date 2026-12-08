import unittest
from src.importer import split_into_examples

class ImportSegmentationTests(unittest.TestCase):
    def test_long_word_respects_limit(self):
        for mode in ("line", "paragraph"):
            with self.subTest(mode=mode):
                chunks = split_into_examples("x" * 120, mode, 1, 40)
                self.assertEqual(["x" * 40] * 3, chunks)

    def test_exact_limit_is_preserved(self):
        self.assertEqual(["x" * 40], split_into_examples("x" * 40, min_chars=1, max_chars=40))

    def test_whitespace_boundaries(self):
        for separator in ("\t", "\u2003", " "):
            with self.subTest(separator=separator):
                text = "a" * 20 + separator + "b" * 20
                self.assertEqual(["a" * 20, "b" * 20], split_into_examples(text, "line", 1, 30))

    def test_invalid_bounds(self):
        for low, high in ((0, 20), (20, 10)):
            with self.assertRaises(ValueError):
                split_into_examples("example", min_chars=low, max_chars=high)

if __name__ == "__main__":
    unittest.main()
