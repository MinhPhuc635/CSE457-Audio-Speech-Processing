"""Names and patterns for common mathematical notation."""
import re

GREEK = {
    "α":"an pha", "β":"bê ta", "γ":"gam ma", "δ":"đen ta", "ε":"ép xi lon",
    "ζ":"dê ta", "η":"ê ta", "θ":"thê ta", "ι":"i ô ta", "κ":"cáp pa",
    "λ":"lam đa", "μ":"miu", "ν":"niu", "ξ":"xi", "ο":"ô mi crôn",
    "π":"pi", "ρ":"rô", "σ":"xích ma", "τ":"tao", "υ":"úp si lon",
    "φ":"phi", "χ":"khi", "ψ":"pờ sai", "ω":"ô mê ga", "ς":"xích ma",
    "ϕ":"phi", "ϑ":"thê ta", "ϱ":"rô", "ϵ":"ép xi lon", "ϖ":"pi",
}
GREEK.update({k.upper(): "xích ma hoa" if k == "σ" else v for k, v in list(GREEK.items()) if len(k.upper()) == 1})
GREEK["Σ"] = "xích ma hoa"

SYMBOLS = {
    **GREEK,
    "∑":"tổng", "∏":"tích", "∐":"đối tích", "∫":"tích phân", "∬":"tích phân kép",
    "∭":"tích phân ba lớp", "∮":"tích phân đường kín", "∂":"đạo hàm riêng",
    "∇":"nabla", "∆":"đen ta", "Δ":"đen ta", "√":"căn bậc hai của",
    "∛":"căn bậc ba của", "∜":"căn bậc bốn của", "∞":"vô cùng",
    "±":"cộng hoặc trừ", "∓":"trừ hoặc cộng", "×":"nhân", "÷":"chia",
    "·":"nhân", "⋅":"nhân", "≠":"khác", "≈":"xấp xỉ", "≃":"xấp xỉ bằng",
    "≅":"đẳng cấu với", "≡":"tương đương với", "≔":"được định nghĩa bằng",
    "≪":"nhỏ hơn nhiều so với", "≫":"lớn hơn nhiều so với", "∝":"tỷ lệ với",
    "≤":"nhỏ hơn hoặc bằng", "≥":"lớn hơn hoặc bằng",
    "∈":"thuộc", "∉":"không thuộc", "∋":"chứa phần tử", "∌":"không chứa phần tử",
    "∅":"tập rỗng", "⊂":"là tập con của", "⊆":"là tập con hoặc bằng của",
    "⊃":"là tập chứa của", "⊇":"là tập chứa hoặc bằng của", "⊊":"là tập con thực sự của",
    "⊄":"không là tập con của", "∪":"hợp", "∩":"giao", "∖":"hiệu",
    "∀":"với mọi", "∃":"tồn tại", "∄":"không tồn tại", "∧":"và", "∨":"hoặc",
    "¬":"phủ định", "⇒":"suy ra", "⇔":"khi và chỉ khi", "⟹":"suy ra",
    "⟺":"khi và chỉ khi", "→":"tiến tới", "←":"mũi tên sang trái",
    "↔":"tương ứng hai chiều", "↦":"ánh xạ tới", "∴":"do đó", "∵":"bởi vì",
    "∠":"góc", "°":"độ", "⊥":"vuông góc với", "∥":"song song với",
    "⊕":"tổng trực tiếp", "⊗":"tích ten xơ", "⊙":"tích chấm trong vòng tròn",
    "≲":"nhỏ hơn hoặc xấp xỉ", "≳":"lớn hơn hoặc xấp xỉ", "≢":"không đồng nhất với",
    "≜":"được định nghĩa là", "⊤":"đúng", "⊨":"thỏa mãn", "⊢":"suy diễn ra",
    "∼":"tương tự", "⋮":"ba chấm dọc", "⋯":"ba chấm ngang", "⋱":"ba chấm chéo",
    "∠":"góc", "∥":"song song với", "⟂":"vuông góc với",
    "∴":"do đó", "∎":"kết thúc chứng minh", "ℵ":"a lét",
}

SUB = dict(zip("₀₁₂₃₄₅₆₇₈₉ᵢⱼₖₙₐₑₒₓₕₗₘₚₛₜ₊₋₌₍₎",
               "0123456789ijknaeoxhlmpst+-=()"))
SUP = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹ⁿⁱᵏᵃᵇᶜᵈᵉᶠᵍʰʲˡᵐᵒᵖʳˢᵗᵘᵛʷˣʸᶻ⁺⁻⁼⁽⁾",
               "0123456789nikabcdefghj l moprstuvwxyz+-=()".replace(" ", "")))
SUB_CHARS = "".join(SUB)
SUP_CHARS = "".join(SUP)
SUB_RUN = "[" + re.escape(SUB_CHARS) + "]+"
SUP_RUN = "[" + re.escape(SUP_CHARS) + "]+"
SCRIPT_PART = r"(?:_" + r"(?:\{[^{}\n]{1,40}\}|[A-Za-z0-9]+)" + r"|\^(?:\{[^{}\n]{1,40}\}|[-+]?\d+|[A-Za-z])|" + SUB_RUN + "|" + SUP_RUN + ")"
SCRIPTED_RE = re.compile(r"(?<!\w)(?P<base>[A-Za-zΑ-Ωα-ωϕϑϱϵϖ]|\d+)(?P<scripts>" + SCRIPT_PART + r"+)(?!\w)")
SCRIPT_ONLY_RE = re.compile(r"(?<!\w)(?:" + SUB_RUN + "|" + SUP_RUN + r")(?!\w)")
LIMIT_RE = re.compile(r"[∑∏∫∬∭∮Σ](?:\s*" + SCRIPT_PART + r"){1,2}")
PART_RE = re.compile(SUB_RUN + "|" + SUP_RUN + r"|_(?:\{[^{}]+\}|[A-Za-z0-9]+)|\^(?:\{[^{}]+\}|[-+]?\d+|[A-Za-z])")
SYMBOL_RE = re.compile("[" + re.escape("".join(SYMBOLS)) + "]")
TEX_ATOM_RE = re.compile(r"\\(?:frac\{[^{}\n]{1,40}\}\{[^{}\n]{1,40}\}|sqrt\{[^{}\n]{1,40}\})")
FUNCTION_NAMES = {"sin":"sin", "cos":"cô sin", "tan":"tang", "cot":"cô tang",
                  "log":"lô ga", "ln":"lô ga tự nhiên", "exp":"hàm mũ",
                  "max":"giá trị lớn nhất", "min":"giá trị nhỏ nhất",
                  "f":"ép", "g":"giê", "h":"hát"}
FUNCTION_PATTERN = r"(?:sin|cos|tan|cot|log|ln|exp|max|min|f|g|h)\s*\([^()\n]{1,60}\)"
FUNCTION_RE = re.compile(r"(?<!\w)(?P<name>sin|cos|tan|cot|log|ln|exp|max|min|f|g|h)\s*\((?P<arg>[^()\n]{1,60})\)")
TEX_SYMBOLS = dict(zip(
    "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau upsilon phi chi psi omega".split(),
    "αβγδεζηθικλμνξοπρστυφχψω"))
TEX_SYMBOLS.update({k.capitalize(): v.upper() for k, v in list(TEX_SYMBOLS.items())})
TEX_SYMBOLS.update({
    "sum":"∑", "prod":"∏", "int":"∫", "iint":"∬", "iiint":"∭", "oint":"∮",
    "partial":"∂", "nabla":"∇", "infty":"∞", "pm":"±", "mp":"∓", "cdot":"⋅",
    "times":"×", "div":"÷", "leq":"≤", "geq":"≥", "neq":"≠", "approx":"≈",
    "equiv":"≡", "propto":"∝", "in":"∈", "notin":"∉", "subset":"⊂",
    "subseteq":"⊆", "supset":"⊃", "supseteq":"⊇", "cup":"∪", "cap":"∩",
    "forall":"∀", "exists":"∃", "land":"∧", "lor":"∨", "neg":"¬",
    "Rightarrow":"⇒", "Leftrightarrow":"⇔", "to":"→", "mapsto":"↦",
})


def expand_tex_symbols(text):
    return re.sub(r"\\([A-Za-z]+)", lambda m: TEX_SYMBOLS.get(m[1], m[0]), text)


def decode_part(part):
    if part.startswith(("_", "^")):
        return ("sub" if part[0] == "_" else "sup", part[1:].strip("{}"))
    table, kind = (SUB, "sub") if part[0] in SUB else (SUP, "sup")
    return kind, "".join(table[c] for c in part)


def expand_scripts(text, base_words, content_words):
    def replace(m):
        out = [base_words(m["base"])]
        for part in PART_RE.findall(m["scripts"]):
            kind, content = decode_part(part)
            if kind == "sup":
                out.append("mũ")
            out.append(content_words(content, kind))
        return " " + " ".join(out) + " "
    return SCRIPTED_RE.sub(replace, text)
