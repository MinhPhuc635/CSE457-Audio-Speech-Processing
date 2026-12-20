"""Regression tests for mathematical notation in Vietnamese TTS."""
import unittest
from normalization_engine import normalize_text


class MathNotationTests(unittest.TestCase):
    def test_scripts(self):
        cases = {
            "x₀": "ích không",
            "x₁₂": "ích mười hai",
            "xᵢ": "ích i",
            "xₖ": "ích ca",
            "xₙ": "ích en nờ",
            "x²": "ích mũ hai",
            "xⁿ": "ích mũ en",
            "x⁻²": "ích mũ âm hai",
            "x^2": "ích mũ hai",
            "x_{i}": "ích i",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(normalize_text(raw)["normalized_text"], expected)

    def test_limits(self):
        for raw in ("∑_{i=1}^{n} x_i", "∑ᵢ₌₁ⁿ xᵢ", r"\sum_{i=1}^{n} x_i"):
            with self.subTest(raw=raw):
                self.assertEqual(normalize_text(raw)["normalized_text"],
                                 "tổng từ i bằng một đến en ích i")
        self.assertEqual(normalize_text("∫₀¹")["normalized_text"], "tích phân từ không đến một")

    def test_symbols(self):
        cases = {"∑":"tổng", "Σ":"xích ma hoa", "∏":"tích", "∂":"đạo hàm riêng",
                 "∇":"nabla", "∞":"vô cùng", "α":"an pha", "∝":"tỷ lệ với",
                 "⊥":"vuông góc với", "⇔":"khi và chỉ khi", r"\alpha":"an pha"}
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(normalize_text(raw)["normalized_text"], expected)

    def test_functions_and_fractions(self):
        cases = {"f(x) = x² + 1":"ép của ích bằng ích mũ hai cộng một",
                 "sin(x) + cos(x)":"sin của ích cộng cô sin của ích",
                 r"\frac{1}{2}":"một phần hai",
                 r"\sqrt{x^2+1}":"căn bậc hai của ích mũ hai cộng một",
                 "x ⊗ y":"ích tích ten xơ i dài"}
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(normalize_text(raw)["normalized_text"], expected)


if __name__ == "__main__":
    unittest.main()
