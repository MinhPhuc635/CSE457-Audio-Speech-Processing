"""Curated MATH rule examples for the local demo, separate from the dataset."""
from math_notation import SYMBOLS, SUB, SUP


def build_math_examples():
    rows = []
    seen = set()

    def add(text, category, keywords=""):
        if text not in seen:
            seen.add(text)
            rows.append({"token": text, "raw_sentence": text, "category": category,
                         "origin_type": "rule_example", "keywords": keywords})

    for example in ("∑", "Σ", "σ", "∑_{i=1}^{n} x_i", "∑ᵢ₌₁ⁿ xᵢ",
                    r"\sum_{i=1}^{n} x_i", "∑_{k=1}^{5} k"):
        add(example, "Sigma và tổng", "sigma tổng summation")
    for example in ("×", "*", r"\*", r"\times", "·", "⋅", "2 × 3", "2 x 3", "2x3", "2 * 3", r"2 \* 3",
                    r"2 \times 3", "a · b", "a ⋅ b", "x × y", "2 × x"):
        add(example, "Dấu nhân", "nhân multiplication times dấu sao")

    for symbol in SYMBOLS:
        add(symbol, "Ký hiệu và chữ Hy Lạp")
    for char in SUB:
        add("x" + char, "Chỉ số dưới")
        add(char, "Chỉ số dưới đứng riêng")
    for char in SUP:
        add("x" + char, "Số mũ")
        add(char, "Số mũ đứng riêng")
    groups = {
        "Phép tính và so sánh": ["2 x 3", r"2 \* 3", "2x + 3 = 7", "a <= b",
            "a >= b", "a ≤ b", "a ≠ b", "x ± y", "x ⊗ y", "α + β ≤ γ", "1/2 ∉ Z"],
        "Tập hợp và logic": ["S = {2,3,4}", "N* = {1,2,3}", "x ∈ R",
            "A ⊆ B ⇔ A ∩ B = A", "A ∪ B", "∀ x ∈ R", "∅", "|S| = 3",
            "J = {x ∈ R | 2 < x < 5}"],
        "Tổng và tích phân": ["∑_{i=1}^{n} x_i", "∑ᵢ₌₁ⁿ xᵢ",
            r"\sum_{i=1}^{n} x_i", "∏_{i=1}^{n} x_i", "∫₀¹ x²",
            "∂", "∇ · F = 0", "∫_{0}^{1} x²"],
        "Chỉ số và lũy thừa": ["x₁₂", "x₀²", "x⁻²", "x^{n+1}",
            "x_i", "x^2", "2x", "x + 2 = 5"],
        "Hàm và căn thức": ["f(x) = x² + 1", "sin(x) + cos(x)", "tan(x)",
            "cot(x)", "log(x)", "ln(x)", "exp(x)", "max(x)", "min(x)",
            r"\frac{1}{2}", r"\frac{x+1}{y}", r"\sqrt{x^2+1}"],
        "LaTeX": [r"\alpha + \beta", r"\forall", r"\infty", r"\leq",
            r"\geq", r"\neq", r"\times", r"\partial", r"\nabla"],
    }
    for category, examples in groups.items():
        for example in examples:
            add(example, category)
    return rows
