"""Regression tests for copied mathematical notation."""
import unittest
from normalization_engine import normalize_text


class MathCopyTests(unittest.TestCase):
    def test_multiplication_and_variable(self):
        cases = {
            "2 x 3": "hai nhân ba",
            "2x3": "hai nhân ba",
            r"2 \* 3": "hai nhân ba",
            "2 * 3": "hai nhân ba",
            "x + 2 = 5": "ích cộng hai bằng năm",
            "2x + 3 = 7": "hai ích cộng ba bằng bảy",
            "x x 3": "ích nhân ba",
            "x": "ích",
            "N*": "tập số tự nhiên dương",
            r"\*": "nhân",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(normalize_text(raw)["normalized_text"], expected)

    def test_copy_and_ocr_with_explanation(self):
        raw = ("J = {x ∈ R 12 \\<x<5}.\n"
               "Tập hợp gồm các số thực lớn hơn 2 nhưng nhỏ hơn 5.\n"
               "Và rõ ràng 8 - S và đọc là 8 không thuộc S.")
        result = normalize_text(raw)
        self.assertIn("thuộc tập số thực sao cho hai nhỏ hơn ích nhỏ hơn năm", result["normalized_text"])
        self.assertIn("tám không thuộc ét", result["normalized_text"])
        self.assertEqual(len(result["notes"]), 2)

    def test_do_not_infer_membership_from_subtraction(self):
        self.assertEqual(normalize_text("8 - S")["normalized_text"], "tám trừ ét")

    def test_escaped_set(self):
        result = normalize_text("N\\* = {x | x là một số nguyên dương}.\\\n")
        self.assertIn("tập số tự nhiên dương bằng tập hợp", result["normalized_text"])
        self.assertNotIn("\\", result["normalized_text"])


if __name__ == "__main__":
    unittest.main()
