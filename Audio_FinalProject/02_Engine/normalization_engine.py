"""Vietnamese text-normalization engine for a TTS front-end demo.
Rule-based tokenization with contextual handling for the project's ten classes.
Uses only Python's standard library.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

CLASSES = ["CARDINAL", "IDENTIFIER", "DATE", "TIME", "DECIMAL", "PERCENT",
           "MEASURE", "FREQUENCY", "ABBREVIATION", "MATH"]
DIGITS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]

UNITS = {
    "hz":"héc", "khz":"ki lô héc", "mhz":"mê ga héc", "ghz":"ghi ga héc",
    "m":"mét", "km":"ki lô mét", "cm":"xen ti mét", "mm":"mi li mét",
    "m²":"mét vuông", "m2":"mét vuông", "km²":"ki lô mét vuông", "km2":"ki lô mét vuông", "km³":"ki lô mét khối", "km3":"ki lô mét khối", "m³":"mét khối", "m3":"mét khối",
    "kg":"ki lô gam", "g":"gam", "mg":"mi li gam", "tấn":"tấn", "°c":"độ xê", "độ c":"độ xê",
    "°f":"độ ép", "mmhg":"mi li mét thủy ngân", "l":"lít", "lít":"lít", "ml":"mi li lít",
    "v":"vôn", "kv":"ki lô vôn", "mv":"mi li vôn", "a":"ampe", "ma":"mi li ampe",
    "w":"oát", "kw":"ki lô oát", "mw":"mê ga oát", "db":"đề xi ben", "ms":"mi li giây",
    "s":"giây", "ppm":"phần triệu", "pa":"pascal", "kpa":"ki lô pascal", "mpa":"mê ga pascal",
    "mbps":"mê ga bit trên giây", "gbps":"gi ga bit trên giây", "tb":"tê ra bai", "gb":"gi ga bai",
    "mb":"mê ga bai", "bit":"bit", "byte":"byte", "km/h":"ki lô mét trên giờ", "m/s":"mét trên giây",
    "m²/s":"mét vuông trên giây", "m3/s":"mét khối trên giây", "l/s":"lít trên giây",
}
ABBREVIATIONS = {
    "pgs.ts":"phó giáo sư tiến sĩ", "pgs ts":"phó giáo sư tiến sĩ", "pgsts":"phó giáo sư tiến sĩ", "gsts":"giáo sư tiến sĩ", "gs.ts":"giáo sư tiến sĩ",
    "gs ts":"giáo sư tiến sĩ", "pgs":"phó giáo sư", "gs":"giáo sư", "ts":"tiến sĩ",
    "ths":"thạc sĩ", "th.s":"thạc sĩ", "bs":"bác sĩ", "ncs":"nghiên cứu sinh",
    "ks":"kỹ sư", "qcvn":"quy chuẩn Việt Nam", "tcvn":"tiêu chuẩn Việt Nam",
    "cntt":"công nghệ thông tin", "đtvt":"điện tử viễn thông", "cpu":"xê pê u",
    "ram":"ram", "rom":"rom", "tts":"ti ti ét", "ai":"ây ai", "rf":"e rờ ép",
    "evn":"e vê en", "bts":"bê tê ét", "dsp":"đê ét pê", "dft":"đê ép tê",
    "fft":"ép ép tê", "fir":"ép ai a", "iir":"ai ai a",
}

DATE_CUE = re.compile(r"\b(?:ngày|hôm|tháng|năm|thứ|vào ngày|từ ngày|đến ngày)\b", re.I)
TIME_CUE = re.compile(r"\b(?:lúc|vào lúc|từ|đến|sáng|trưa|chiều|tối|đêm|giờ|khai mạc|bắt đầu|kết thúc|diễn ra|xuất phát|hạ cánh)\b", re.I)
VERSION_CUE = re.compile(r"\b(?:ios|ipados|android|phiên bản|bản cập nhật|version|ver\.?|firmware)\b", re.I)
MATH_CUE = re.compile(r"\b(?:toán|phương trình|biểu thức|phép tính|nghiệm|định lý|công thức|tập hợp|tập con|lực lượng)\b", re.I)


def under_100(n: int) -> str:
    if n < 10:
        return DIGITS[n]
    if n < 20:
        return "mười" + ("" if n == 10 else " " + ("lăm" if n % 10 == 5 else DIGITS[n % 10]))
    tens, ones = divmod(n, 10)
    return DIGITS[tens] + " mươi" + ("" if not ones else " mốt" if ones == 1 else " lăm" if ones == 5 else " " + DIGITS[ones])


def under_1000(n: int) -> str:
    if n < 100:
        return under_100(n)
    hundreds, rem = divmod(n, 100)
    out = DIGITS[hundreds] + " trăm"
    if rem:
        out += " lẻ " + DIGITS[rem] if rem < 10 else " " + under_100(rem)
    return out


def integer_words(value: int | str) -> str:
    n = int(value)
    if n < 0:
        return "âm " + integer_words(-n)
    if n < 1000:
        return under_1000(n)
    parts = []
    for base, label in ((10**12, "nghìn tỷ"), (10**9, "tỷ"), (10**6, "triệu"), (1000, "nghìn")):
        if n >= base:
            q, n = divmod(n, base)
            parts.extend((integer_words(q), label))
    if n:
        parts.append(under_1000(n))
    return " ".join(parts)


def read_number(text: str) -> str:
    s = str(text).strip().replace("\u00a0", "").replace(" ", "")
    if not s:
        return ""
    sign = ""
    if s.startswith(("-", "−")):
        sign, s = "âm ", s[1:]
    def decimal_part(part: str) -> str:
        # Preserve leading zeroes in a fractional component (e.g. .05),
        # otherwise read the component as a whole number (11.12 -> mười hai).
        if len(part) > 1 and part.startswith("0"):
            return " ".join(DIGITS[int(x)] for x in part)
        return integer_words(part)
    if "," in s:
        left, right = s.split(",", 1)
        left = left.replace(".", "")
        if right.isdigit():
            return sign + integer_words(left or "0") + " phẩy " + decimal_part(right)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):
        return sign + integer_words(s.replace(".", ""))
    if re.fullmatch(r"\d+\.\d+", s):
        left, right = s.split(".", 1)
        return sign + integer_words(left) + " phẩy " + decimal_part(right)
    if s.isdigit():
        return sign + integer_words(s)
    return sign + s


def date_words(token: str) -> str:
    s = re.sub(r"(?i)^(?:ngày|tháng)\s+", "", token.strip())
    local_dt = re.fullmatch(r"(.+?)\s+(\d{1,2}:\d{2}(?::\d{2})?)(?:\s+(?:GMT|UTC)\s*([+-])(\d{1,2})(?::(\d{2}))?)?", s, re.I)
    if local_dt:
        out = date_words(local_dt[1]) + ", " + time_words(local_dt[2])
        if local_dt[3]:
            out += f", múi giờ quốc tế {'cộng' if local_dt[3] == '+' else 'trừ'} {integer_words(local_dt[4])}"
            if local_dt[5] and local_dt[5] != "00":
                out += f" phút {integer_words(local_dt[5])}"
        return out
    iso_date = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if iso_date:
        return f"ngày {integer_words(iso_date[3])} tháng {integer_words(iso_date[2])} năm {integer_words(iso_date[1])}"
    iso = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?(Z|([+-])(\d{2}):(\d{2}))?", s, re.I)
    if iso:
        out = f"ngày {integer_words(iso[3])} tháng {integer_words(iso[2])} năm {integer_words(iso[1])}, {integer_words(iso[4])} giờ {integer_words(iso[5])} phút"
        if iso[6] and iso[6] != "00":
            out += f" {integer_words(iso[6])} giây"
        return out
    m = re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})", s)
    if m:
        day, month = m[1], m[2]
        # Some scraped metadata uses US MM/DD/YYYY when the day is > 12.
        if int(month) > 12 and int(day) <= 12:
            day, month = month, day
        return f"ngày {integer_words(day)} tháng {integer_words(month)} năm {integer_words(m[3])}"
    m = re.fullmatch(r"(\d{1,2})/(\d{4})", s)
    if m:
        return f"tháng {integer_words(m[1])} năm {integer_words(m[2])}"
    m = re.fullmatch(r"(\d{1,2})\.(\d{4})", s)
    if m:
        return f"tháng {integer_words(m[1])} năm {integer_words(m[2])}"
    m = re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})", s)
    if m:
        return f"ngày {integer_words(m[1])} tháng {integer_words(m[2])}"
    if re.fullmatch(r"\d{4}", s):
        return "năm " + integer_words(s)
    return "ngày " + s


def time_words(token: str) -> str:
    s = token.strip().lower()
    m = re.fullmatch(r"(\d{1,2}):(\d{2})(?::(\d{2}))?", s)
    if m:
        out = integer_words(m[1]) + " giờ " + integer_words(m[2]) + " phút"
        if m[3] and m[3] != "00":
            out += " " + integer_words(m[3]) + " giây"
        return out
    m = re.fullmatch(r"(\d{1,2})h(\d{1,2})?", s)
    if m:
        out = integer_words(m[1]) + " giờ"
        if m[2]:
            out += " " + integer_words(m[2]) + " phút"
        return out
    m = re.fullmatch(r"(\d{1,2})\s*giờ(?:\s*(\d{1,2})\s*phút)?", s)
    if m:
        out = integer_words(m[1]) + " giờ"
        if m[2]:
            out += " " + integer_words(m[2]) + " phút"
        return out
    return read_number(s)


def speak_code(token: str) -> str:
    names = {"A":"a", "B":"bê", "C":"xê", "D":"dê", "E":"e", "F":"ép", "G":"giê", "H":"hát",
             "I":"i", "J":"giây", "K":"ca", "L":"el", "M":"em", "N":"en", "O":"ô", "P":"pê",
             "Q":"quy", "R":"rờ", "S":"ét", "T":"tê", "U":"u", "V":"vê", "W":"vê kép", "X":"ích",
             "Y":"i dài", "Z":"dét"}
    parts = []
    for ch in token:
        if ch.isdigit():
            parts.append(DIGITS[int(ch)])
        elif ch.isalpha():
            parts.append(names.get(ch.upper(), ch.lower()))
        elif ch in "-_. /":
            parts.append({"-":"gạch ngang", "_":"gạch dưới", ".":"chấm", "/":"gạch chéo", " ":""}[ch])
    return " ".join(p for p in parts if p)


def unit_words(unit: str) -> str:
    return UNITS.get(unit.strip().lower(), unit.strip())


def numeric_with_unit(token: str) -> str:
    m = re.fullmatch(r"\s*([+-]?\d[\d.,]*)\s*[-–]\s*([+-]?\d[\d.,]*)\s*(.+?)\s*", token)
    if m:
        return f"{read_number(m[1])} đến {read_number(m[2])} {unit_words(m[3])}"
    m = re.fullmatch(r"\s*([+-]?\d[\d.,]*)\s*(.+?)\s*", token)
    if m:
        return f"{read_number(m[1])} {unit_words(m[2])}"
    return token


@dataclass(frozen=True)
class Candidate:
    start: int
    end: int
    cls: str
    token: str
    priority: int

ISO_DATETIME_RE = re.compile(r"(?<!\d)\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2})?(?!\d)", re.I)
DATE_PART = r"(?:(?:0?[1-9]|1[0-2]|[12]\d|3[01])[/.-](?:0?[1-9]|1[0-2]|[12]\d|3[01])[/.-](?:19|20)\d{2}|(?:19|20)\d{2}-\d{2}-\d{2})"
DATE_TEXT_DATETIME_RE = re.compile(r"(?<!\d)(?:ngày\s*)?" + DATE_PART + r"\s+\d{1,2}:\d{2}(?::\d{2})?(?:\s+(?:GMT|UTC)\s*[+-]\d{1,2}(?::\d{2})?)?(?!\d)", re.I)
DATE_RE = re.compile(r"(?<!\d)(?:ngày\s*)?(?:(?:0?[1-9]|1[0-2]|[12]\d|3[01])[/.-](?:0?[1-9]|1[0-2]|[12]\d|3[01])[/.-](?:19|20)\d{2}|(?:19|20)\d{2}-\d{2}-\d{2})(?!\d)|(?<!\d)(?:0?[1-9]|1[0-2])/(?:19|20)\d{2}(?!\d)|(?<!\d)(?:tháng\s*)?(?:0?[1-9]|1[0-2])\.(?:19|20)\d{2}(?!\d)", re.I)
DATE_SHORT_RE = re.compile(r"(?<![\d/])(?:0?[1-9]|[12]\d|3[01])[/.-](?:0?[1-9]|1[0-2])(?!\d)(?![/.-]\d)")
TIME_RE = re.compile(r"(?<!\d)(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?!\d)|(?<!\d)(?:[01]?\d|2[0-3])h(?:[0-5]\d)?(?!\w)|(?<!\d)(?:[01]?\d|2[0-3])\s*giờ(?:\s*[0-5]?\d\s*phút)?(?!\w)", re.I)
FREQ_RE = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?(?:\s*[-–]\s*\d+(?:[.,]\d+)?)?\s*(?:GHz|MHz|kHz|Hz)\b", re.I)
PERCENT_RE = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?(?:\s*[-–]\s*\d+(?:[.,]\d+)?)?\s*%")
UNIT_ALTS = "km/h|m/s|m²/s|m³/s|l/s|mmHg|°\\s*[CF]|độ\\s*[CF]|km²|km2|m²|m2|km³|km3|m³|m3|km|cm|mm|kg|mg|g|tấn|ml|lít|l|kW|MW|W|kV|mV|V|mA|A|dB|ms|s|phút|giờ|Mbps|Gbps|GB|MB|TB|ppm|kPa|MPa|Pa|Hz"
MEASURE_RE = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?(?:\s*[-–]\s*\d+(?:[.,]\d+)?)?\s*(?:" + UNIT_ALTS + r")(?![A-Za-zÀ-ỹ])", re.I)
ABBR_RE = re.compile(r"(?<!\w)(?:PGS\.?\s*TS\.?|P\.GS\.?|GS\.?|TS\.?|ThS\.?|NCS\.?|BS\.?|KS\.?|QCVN|TCVN|CNTT|ĐTVT|DSP|DFT|FFT|FIR|IIR|CPU|RAM|ROM|TTS|AI|RF|EVN|BTS)(?!\w)")
ID_RE = re.compile(r"(?<!\w)(?:[2-6]G|[A-Z]{1,8}[-/]\d[A-Z0-9/-]*|[A-Z]{1,8}\d[A-Z0-9.-]*|\d+[A-Z])(?!\w)")
DECIMAL_RE = re.compile(r"(?<![\w/])[-+]?\d+[.,]\d+(?![\w/])")
CARDINAL_RE = re.compile(r"(?<![\w/.,])[-+]?\d{1,3}(?:[., ]\d{3})+|(?<![\w/.,])[-+]?\d+(?![\w/.,])")
SET_NAME_PATTERN = r"[A-Za-z](?:[A-Za-z0-9₀-₉ₙ]|_[A-Za-z0-9]+)*\*?"
SET_LABEL_PATTERN = SET_NAME_PATTERN + r"(?:\s*(?:∪|∩|∖|\\cup|\\cap|\\setminus)\s*" + SET_NAME_PATTERN + r")*"
SET_RE = re.compile(r"(?<!\w)(?:" + SET_LABEL_PATTERN + r"\s*=\s*)?\{[^{}\n]{1,180}\}")
TEX_OVERLINE_RE = re.compile(r"\\overline\{[^{}]+\}")
MATH_EXPR_RE = re.compile(r"(?<![\w/])(?:[A-Za-z][A-Za-z0-9₀-₉⁰¹²³⁴⁵⁶⁷⁸⁹]*|\d+(?:[.,]\d+)?|\([^()\n]+\))(?:\s*(?:[+−×÷=<>≤≥≈≠∈∉⊂⊆∩∪∧∨⇒]|(?<!\w)-(?!\w))\s*(?:[A-Za-z][A-Za-z0-9₀-₉⁰¹²³⁴⁵⁶⁷⁸⁹]*|\d+(?:[.,]\d+)?|\([^()\n]+\))){1,8}(?!\w)")
FRACTION_RE = re.compile(r"(?<![\w/])\d+\s*/\s*\d+(?![\w/])")
FRACTION_REL_RE = re.compile(r"(?<![\w/])\d+\s*/\s*\d+\s*(?:∈|∉|=|≠|<|>|≤|≥|⊂|⊆)\s*[A-Za-z](?:[₀-₉])?(?!\w)")


CARDINALITY_RE = re.compile(r"(?<!\w)\|[^|\n]{1,80}\|\s*(?:=|≈|≠|≤|≥|<|>)\s*\|[^|\n]{1,80}\|(?:\s*[⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ])?")
ROOT_EXPR_RE = re.compile(r"(?<!\w)√\s*\d+(?:[.,]\d+)?\s*(?:=|≈|≠|≤|≥|<|>)\s*\d+(?:[.,]\d+)?")
MATH_POWER_EQ_RE = re.compile(r"(?<!\w)(?:\d+(?:[.,]\d+)?|[A-Za-z])(?:[⁰¹²³⁴⁵⁶⁷⁸⁹]|\^\{?\d+\}?)[)]?\s*(?:=|≈|≠|≤|≥|<|>)\s*\d+(?:[.,]\d+)?")
MATH_IMPLICIT_EQ_RE = re.compile(r"(?<!\w)[A-Za-z](?:[₀-₉])?\s*=\s*\d+[A-Za-z](?:[₀-₉])?(?:\s*/\s*(?:ε|\\epsilon))?(?!\w)")
MATH_TRAILING_UNIT_RE = re.compile(r"\s*(?:km²|km2|m²|m2|km³|km3|m³|m3)(?![A-Za-zÀ-ỹ])", re.I)


def _math_candidate(text: str, start: int, end: int, token: str) -> Candidate:
    unit = MATH_TRAILING_UNIT_RE.match(text[end:])
    if unit:
        end += unit.end()
        token = text[start:end].strip()
    return Candidate(start, end, "MATH", token.strip(), 0)

def _math_candidates(text: str) -> Iterable[Candidate]:
    for pattern in (CARDINALITY_RE, ROOT_EXPR_RE, MATH_POWER_EQ_RE, MATH_IMPLICIT_EQ_RE):
        for m in pattern.finditer(text):
            yield _math_candidate(text, m.start(), m.end(), m.group())
    for pattern in (SET_RE, TEX_OVERLINE_RE, MATH_EXPR_RE):
        for m in pattern.finditer(text):
            token = m.group().strip()
            # A simple numeric interval is a range, not automatically an equation.
            if re.fullmatch(r"\d[\d.,]*\s*[-–]\s*\d[\d.,]*", token):
                if not MATH_CUE.search(text) and not re.search(r"[=<>≤≥≈≠]", token):
                    continue
            if pattern is MATH_EXPR_RE and "-" in token and not re.search(r"[=<>≤≥≈≠+×÷∈∉⊂⊆∩∪]", token):
                if not MATH_CUE.search(text):
                    continue
            yield _math_candidate(text, m.start(), m.end(), token)
    for m in FRACTION_REL_RE.finditer(text):
        yield Candidate(m.start(), m.end(), "MATH", m.group().strip(), 0)
    for m in FRACTION_RE.finditer(text):
        token = m.group().strip()
        # In a set/number context, a slash may mean a date; math context resolves it as a fraction.
        around = text[max(0, m.start()-45):min(len(text), m.end()+45)]
        if MATH_CUE.search(around) or re.search(r"[∈∉{}|]", around):
            yield Candidate(m.start(), m.end(), "MATH", token, 0)
    # Standalone symbols still need a spoken form.
    for m in re.finditer(r"∅|∀|∃|√\s*\d+|π|∞", text):
        yield Candidate(m.start(), m.end(), "MATH", m.group(), 0)


def find_candidates(text: str) -> list[Candidate]:
    found: list[Candidate] = list(_math_candidates(text))
    for m in DATE_TEXT_DATETIME_RE.finditer(text):
        found.append(Candidate(m.start(), m.end(), "TIME", m.group(), 0))
    for m in ISO_DATETIME_RE.finditer(text):
        found.append(Candidate(m.start(), m.end(), "TIME", m.group(), 0))
    patterns = [
        ("DATE", DATE_RE, 1), ("TIME", TIME_RE, 2), ("FREQUENCY", FREQ_RE, 3),
        ("PERCENT", PERCENT_RE, 4), ("MEASURE", MEASURE_RE, 5),
        ("ABBREVIATION", ABBR_RE, 6), ("IDENTIFIER", ID_RE, 7),
        ("DECIMAL", DECIMAL_RE, 8), ("CARDINAL", CARDINAL_RE, 9),
    ]
    for cls, pattern, priority in patterns:
        for m in pattern.finditer(text):
            token = m.group().strip()
            candidate_cls = cls
            candidate_priority = priority
            left = text[max(0, m.start()-70):m.start()]
            right = text[m.end():min(len(text),m.end()+50)]
            # Context cues must stay in the same clause; a later equation must
            # not make an earlier date look mathematical.
            left = re.split(r"[;!?]|\.(?=\s+[A-ZÀ-Ỹ])", left)[-1]
            right = re.split(r"[;!?]|\.(?=\s+[A-ZÀ-Ỹ])", right)[0]
            if candidate_cls == "DATE":
                context = left + " " + right
                if re.fullmatch(r"\d{1,2}\.\d{4}", token) and not re.search(r"\btháng\b", context, re.I):
                    continue
                if re.fullmatch(r"\d{1,2}[/.-]\d{1,2}", token):
                    math_context = MATH_CUE.search(context) or re.search(r"[+−×÷=<>≤≥≈≠∈∉^√]", context)
                    # D.M is the common Vietnamese short date form. Outside math,
                    # resolve valid day.month values as dates even without a cue.
                    if math_context or ("." not in token and not DATE_CUE.search(context)):
                        continue
            if candidate_cls == "TIME" and "h" in token.lower() and ":" not in token:
                if not TIME_CUE.search(left + " " + right) and not re.search(r"\d{1,2}h\d{2}",token,re.I):
                    continue
            if candidate_cls == "DECIMAL" and VERSION_CUE.search(left):
                candidate_cls = "IDENTIFIER"
                candidate_priority = 7
            if candidate_cls == "MEASURE" and re.fullmatch(r"\d+\s*G", token):
                candidate_cls = "IDENTIFIER"
                candidate_priority = 0
            found.append(Candidate(m.start(), m.end(), candidate_cls, token, candidate_priority))
    # Resolve ambiguous d/m values: dates need a cue; math fractions are captured above.
    for m in DATE_SHORT_RE.finditer(text):
        left = text[max(0,m.start()-70):m.start()]
        right = text[m.end():min(len(text),m.end()+50)]
        left = re.split(r"[;!?]|\.(?=\s+[A-ZÀ-Ỹ])", left)[-1]
        right = re.split(r"[;!?]|\.(?=\s+[A-ZÀ-Ỹ])", right)[0]
        context = left + " " + right
        math_context = MATH_CUE.search(context) or re.search(r"[+−×÷=<>≤≥≈≠∈∉^√]", context)
        if DATE_CUE.search(context) or ("." in m.group() and not math_context):
            start = m.start()
            prefix = re.search(r"(?i)\bngày\s+$", text[:start])
            if prefix:
                start = prefix.start()
            found.append(Candidate(start,m.end(),"DATE",text[start:m.end()],1))
    found.sort(key=lambda c: (c.start, -(c.end-c.start), c.priority))
    chosen: list[Candidate] = []
    cursor = -1
    for c in found:
        if c.start >= cursor:
            chosen.append(c)
            cursor = c.end
    return chosen


def _set_name(name: str) -> str:
    names = {"N":"tập số tự nhiên", "N*":"tập số tự nhiên dương", "Z":"tập số nguyên",
             "Q":"tập số hữu tỉ", "R":"tập số thực", "C":"tập số phức"}
    return names.get(name.strip(), _letter(name.strip()))


def _math_symbol(name: str) -> str:
    """Read a set/symbol label, including a conventional n subscript."""
    s = name.strip()
    sub = re.fullmatch(r"([A-Za-z])(?:([₀-₉ₙ])|_([0-9n]))", s)
    if sub:
        suffix = sub[2] or sub[3]
        numeric = suffix.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
        spoken = "en nờ" if suffix in ("ₙ", "n") else integer_words(numeric)
        return _letter(sub[1]) + " chỉ số " + spoken
    return _set_name(s)


def _set_label_words(label: str) -> str:
    for pattern, phrase in ((r"(?:∪|\\cup)", "hợp"), (r"(?:∩|\\cap)", "giao"),
                            (r"(?:∖|\\setminus)", "hiệu")):
        parts = re.split(r"\s*" + pattern + r"\s*", label)
        if len(parts) > 1:
            spoken_parts = [_math_symbol(part) for part in parts]
            return phrase + " của " + " và ".join(spoken_parts)
    return _math_symbol(label)


def _letter(text: str) -> str:
    text = text.strip()
    table = {"A":"a", "B":"bê", "C":"xê", "D":"dê", "E":"e", "F":"ép", "G":"giê", "H":"hát",
             "I":"i", "J":"giê", "K":"ca", "L":"el", "M":"em", "N":"en", "O":"ô", "P":"pê",
             "Q":"quy", "R":"rờ", "S":"ét", "T":"tê", "U":"u", "V":"vê", "W":"vê kép", "X":"ích",
             "Y":"i dài", "Z":"dét", "x":"ích", "y":"i", "z":"dét", "n":"en", "s":"ét", "i":"i"}
    return table.get(text, " ".join(table.get(ch, ch) for ch in text))


def _read_condition(text: str) -> str:
    s = text.strip().strip("() ")
    # Parenthesized conjunctions in set-builder notation.
    parts = re.split(r"\s*(?:∧|\\land)\s*", s)
    if len(parts) > 1:
        return " và ".join(_read_condition(p) for p in parts)
    parts = re.split(r"\s*(?:∨|\\lor)\s*", s)
    if len(parts) > 1:
        return " hoặc ".join(_read_condition(p) for p in parts)
    s = re.sub(r"\\leq|≤", " nhỏ hơn hoặc bằng ", s)
    s = re.sub(r"\\geq|≥", " lớn hơn hoặc bằng ", s)
    s = re.sub(r"\\notin|∉", " không thuộc ", s)
    s = re.sub(r"\\in|∈", " thuộc ", s)
    s = re.sub(r"\\neq|≠", " khác ", s)
    s = re.sub(r"<=", " nhỏ hơn hoặc bằng ", s)
    s = re.sub(r">=", " lớn hơn hoặc bằng ", s)
    s = re.sub(r"<", " nhỏ hơn ", s)
    s = re.sub(r">", " lớn hơn ", s)
    s = re.sub(r"=", " bằng ", s)
    s = re.sub(r"\^2|²", " bình phương", s)
    s = re.sub(r"\^3|³", " mũ ba", s)
    s = re.sub(r"\s*([+−-])\s*", lambda m: " cộng " if m[1] == "+" else " trừ ", s)
    s = re.sub(r"\s+", " ", s).strip()
    # Speak digits as Vietnamese words without rewriting the already expanded operators.
    s = re.sub(r"\d+(?:[.,]\d+)?", lambda m: read_number(m.group()), s)
    return re.sub(r"(?<!\w)([A-Za-z])(?!\w)", lambda m: "en nờ" if m[1].lower() == "n" else _letter(m[1]), s)


def _set_expression(text: str) -> str | None:
    s = text.strip()
    # TeX and Unicode set complements.
    s = re.sub(r"\\overline\{([^{}]+)\}", lambda m: "phần bù của " + _set_expression(m[1]).removeprefix("tập hợp ") if _set_expression(m[1]) else "phần bù của " + m[1], s)
    label = ""
    mlabel = re.match(r"^(" + SET_LABEL_PATTERN + r")\s*=\s*", s)
    if mlabel:
        label = mlabel[1]
        s = s[mlabel.end():]
    if not (s.startswith("{") and s.endswith("}")):
        return None
    body = s[1:-1].strip()
    sep = re.search(r"[|/]", body)
    if sep:
        definition = body[:sep.start()].strip().strip("() ")
        condition = body[sep.end():].strip().strip("() ")
        if "∈" in definition:
            var, domain = definition.split("∈",1)
            variable = _letter(var.strip())
            domain_spoken = _set_name(domain.strip())
            out = f"tập hợp các {variable} thuộc {domain_spoken} sao cho {_read_condition(condition)}"
        else:
            out = f"tập hợp các {_letter(definition)} sao cho {_read_condition(condition)}"
    else:
        items = [item.strip() for item in body.split(",") if item.strip()]
        out = "tập hợp gồm " + ", ".join(_read_condition(item) for item in items)
    if label:
        composite = bool(re.search(r"(?:∪|∩|∖|\\cup|\\cap|\\setminus)", label))
        return f"{_set_label_words(label)} {'là' if composite else 'bằng'} " + out
    return out


def math_words(token: str) -> str:
    s = token.strip().rstrip(".,;:!?")
    # Parse set-builder comprehensions before individual operators. In this notation,
    # slash or vertical bar is read as "sao cho", and braces mark a set.
    brace_start = s.find("{")
    brace_end = s.rfind("}")
    if brace_start >= 0 and brace_end > brace_start:
        prefix = s[:brace_start].strip()
        body = s[brace_start:brace_end+1]
        set_reading = _set_expression(prefix + body)
        if set_reading:
            suffix = s[brace_end+1:].strip()
            return set_reading + (" " + _math_fragment(suffix) if suffix else "")
    return _math_fragment(s)


def _math_fragment(text: str) -> str:
    s = text.strip()
    s = re.sub(r"(?i)(?<!\w)(km²|km2|m²|m2|km³|km3|m³|m3)(?!\w)", lambda m: unit_words(m[1]), s)
    # Preserve the conventional N* notation before treating '*' as an operator.
    s = re.sub(r"\bN\s*\*", "tập số tự nhiên dương", s)
    s = re.sub(r"(\d+[A-Za-z](?:[₀-₉])?)\s*/\s*(?:ε|\\epsilon)", r"\1 chia cho epsilon", s)
    # Set cardinality bars, e.g. |S^n| = |S|^n.
    sup_words = {"⁰":"không", "¹":"một", "²":"hai", "³":"ba", "⁴":"bốn", "⁵":"năm", "⁶":"sáu", "⁷":"bảy", "⁸":"tám", "⁹":"chín", "ⁿ":"en"}
    s = re.sub(r"\|([^|]+)\|([⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ])?", lambda m: " lực lượng của tập " + _math_fragment(m[1]) + (" mũ " + sup_words[m[2]] if m[2] else "") + " ", s)
    # Common semantic cases first.
    s = re.sub(r"\\frac\{(\d+)\}\{(\d+)\}", lambda m: read_number(m[1])+" phần "+read_number(m[2]), s)
    s = re.sub(r"\\sqrt\{([^{}]+)\}", lambda m: "căn bậc hai của " + _math_fragment(m[1]), s)
    s = re.sub(r"\\overline\{([^{}]+)\}", lambda m: "phần bù của " + _math_fragment(m[1]), s)
    replacements = [
        (r"\\varnothing|\\emptyset|∅", " tập rỗng "),
        (r"\\epsilon|ε", " epsilon "),
        (r"\\forall|∀", " với mọi "), (r"\\exists|∃", " tồn tại "),
        (r"\\Rightarrow|⇒|⟹", " suy ra "), (r"\\land|∧", " và "), (r"\\lor|∨", " hoặc "),
        (r"\\notin|∉", " không thuộc "), (r"\\in|∈", " thuộc "),
        (r"\\subseteq|⊆", " là tập con hoặc bằng của "), (r"\\subset|⊂", " là tập con của "),
        (r"\\cup|∪", " hợp "), (r"\\cap|∩", " giao "), (r"\\setminus|∖", " trừ "),
        (r"\\times|×", " nhân "), (r"÷", " chia "), (r"≤|\\leq", " nhỏ hơn hoặc bằng "),
        (r"≥|\\geq", " lớn hơn hoặc bằng "), (r"≈", " xấp xỉ "), (r"≠|\\neq", " khác "),
        (r"<", " nhỏ hơn "), (r">", " lớn hơn "), (r"=", " bằng "), (r"\+", " cộng "),
    ]
    # TeX braces are syntax, not spoken characters.
    s = s.replace(r"\left", "").replace(r"\right", "")
    for pattern, spoken in replacements:
        s = re.sub(pattern, spoken, s)
    s = s.replace("−", " trừ ").replace("-", " trừ ").replace("*", " sao ")
    s = re.sub(r"(?<=\d)\s*[xX]\s*(?=\d)", " nhân ", s)
    s = s.replace("√", " căn bậc hai của ").replace("π", " pi ").replace("∞", " vô cùng ")
    s = re.sub(r"\\mathrm\{([^{}]+)\}", r"\1", s)
    # Subscript/superscript symbols are spoken explicitly.
    sup = {"⁰":"không", "¹":"một", "²":"hai", "³":"ba", "⁴":"bốn", "⁵":"năm", "⁶":"sáu", "⁷":"bảy", "⁸":"tám", "⁹":"chín", "ⁿ":"en"}
    sub = {"₀":"không", "₁":"một", "₂":"hai", "₃":"ba", "₄":"bốn", "₅":"năm", "₆":"sáu", "₇":"bảy", "₈":"tám", "₉":"chín", "ₙ":"en nờ", "ᵢ":"i"}
    # Numeric powers need the same spoken expansion as letter powers.
    s = re.sub(r"(?<!\w)(\d+)([⁰¹²³⁴⁵⁶⁷⁸⁹])(?=\W|$)", lambda m: read_number(m[1]) + " mũ " + sup[m[2]], s)
    s = re.sub(r"(?<=[A-Za-z])([⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ])", lambda m: " mũ " + sup[m[1]], s)
    s = re.sub(r"(?<=[A-Za-z])([₀₁₂₃₄₅₆₇₈₉ₙᵢ])", lambda m: " chỉ số " + sub[m[1]], s)
    # In an already-recognized equation, adjacency such as 2S is an implicit
    # coefficient-variable product, not the seconds unit.
    s = re.sub(r"(?<!\w)(\d+)([A-Za-z])(?=\W|$)", lambda m: read_number(m[1]) + " " + _letter(m[2]), s)
    # Normalize numbers, set names, then variable names. Protect operator words.
    s = re.sub(r"\d+(?:[.,]\d+)?", lambda m: read_number(m.group()), s)
    for letter, name in (("N","tập số tự nhiên"),("Z","tập số nguyên"),("Q","tập số hữu tỉ"),("R","tập số thực"),("C","tập số phức")):
        s = re.sub(rf"\b{letter}\b", name, s)
    s = re.sub(r"(?<!\w)([A-Za-z])(?=\s|$|[,)])", lambda m: " " + _letter(m[1]) + " ", s)
    while s.count(")") > s.count("("):
        s = s.replace(")", "", 1)
    s = re.sub(r"[{}()\[\]]", " ", s)
    s = s.replace("|", " sao cho ").replace("/", " phần ").replace(",", ", ")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+,", ",", s)
    return s


def _normalize_token(token: str, cls: str) -> str:
    t = token.strip()
    cls = cls.upper()
    if cls == "CARDINAL":
        return read_number(t)
    if cls == "DECIMAL":
        return read_number(t)
    if cls == "DATE":
        return date_words(t)
    if cls == "TIME":
        if ISO_DATETIME_RE.fullmatch(t) or DATE_TEXT_DATETIME_RE.fullmatch(t):
            return date_words(t)
        return time_words(t)
    if cls == "PERCENT":
        m = re.fullmatch(r"\s*(\d[\d.,]*)\s*[-–]\s*(\d[\d.,]*)\s*%\s*",t)
        if m:
            return f"{read_number(m[1])} đến {read_number(m[2])} phần trăm"
        return read_number(t.rstrip("% ")) + " phần trăm"
    if cls in ("MEASURE", "FREQUENCY"):
        return numeric_with_unit(t)
    if cls == "ABBREVIATION":
        normalized = t.lower().replace(".", "").strip()
        return ABBREVIATIONS.get(normalized, " ".join(_letter(ch) for ch in t if ch.isalpha()))
    if cls == "IDENTIFIER":
        if re.fullmatch(r"[2-6]G", t, re.I):
            return integer_words(t[0]) + " gờ"
        return speak_code(t)
    if cls == "MATH":
        return math_words(t)
    return t


def normalize_text(text: str, token_class_hint: str | None = None) -> dict:
    """Return a normalized sentence plus token-level trace for the web demo."""
    raw = str(text or "").strip()
    # A chain of word labels joined with > is a navigation/step sequence, not
    # a greater-than relation. Commas provide a short, audible pause in TTS.
    if raw.count(">") >= 2 and not MATH_CUE.search(raw) and not re.search(r"\d\s*>\s*\d", raw):
        raw = re.sub(r"\s*>\s*", ", ", raw)
    if not raw:
        return {"normalized_text":"", "tokens":[], "message":"Nhập văn bản để chuẩn hóa."}
    hint = (token_class_hint or "AUTO").upper()
    if hint != "AUTO":
        spoken = _normalize_token(raw, hint)
        if hint in ("DATE", "TIME") and spoken.startswith("ngày "):
            spoken = "N" + spoken[1:]
        return {"normalized_text":spoken, "tokens":[{"token":raw,"class":hint,"normalized_text":spoken}],"message":"Đã áp dụng lớp token được chọn."}
    candidates = find_candidates(raw)
    parts=[]
    trace=[]
    cursor=0
    for c in candidates:
        parts.append(raw[cursor:c.start])
        spoken=_normalize_token(c.token,c.cls)
        prefix = raw[:c.start].rstrip()
        if c.cls in ("DATE", "TIME") and spoken.startswith("ngày ") and (not prefix or prefix.endswith((".", "!", "?", "\n"))):
            spoken = "N" + spoken[1:]
        parts.append(spoken)
        trace.append({"token":c.token,"class":c.cls,"normalized_text":spoken,"start":c.start,"end":c.end})
        cursor=c.end
    parts.append(raw[cursor:])
    result="".join(parts)
    result=re.sub(r"[ \t]{2,}"," ",result)
    result=re.sub(r"\s+([,.;:!?])",r"\1",result)
    result=re.sub(r"([,;:])(?=\S)",r"\1 ",result)
    return {"normalized_text":result.strip(),"tokens":trace,"message":f"Đã nhận diện {len(trace)} token."}


def normalize_token(token: str, token_class: str) -> str:
    if token_class.upper() not in CLASSES:
        raise ValueError("Lớp token không được hỗ trợ.")
    return _normalize_token(token, token_class)
