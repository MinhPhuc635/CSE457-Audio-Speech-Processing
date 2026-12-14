"""Rule-label scraped Vietnamese token candidates; outputs automatic draft labels.

This never creates examples. It normalizes token strings already present in the
web-scraped CSV and marks every generated target for human review.
"""
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT = PROJECT_ROOT / "01_Dataset" / "Vietnamese_TN_WebScraped_3000.csv"
OUTPUT = INPUT  # update the existing article-only dataset in place

DIGITS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]
LETTER_NAMES = {
    "A":"ây", "B":"bê", "C":"xê", "D":"dê", "E":"e", "F":"ép", "G":"giê",
    "H":"hát", "I":"i", "J":"giây", "K":"ca", "L":"el", "M":"em", "N":"en",
    "O":"ô", "P":"pê", "Q":"quy", "R":"e rờ", "S":"ét", "T":"tê", "U":"u",
    "V":"vê", "W":"vê kép", "X":"ích", "Y":"i dài", "Z":"dét",
}
UNITS = {
    "hz":"héc", "khz":"ki lô héc", "mhz":"mê ga héc", "ghz":"ghi ga héc",
    "m":"mét", "km":"ki lô mét", "cm":"xen ti mét", "mm":"mi li mét",
    "m²":"mét vuông", "m2":"mét vuông", "km²":"ki lô mét vuông", "m³":"mét khối",
    "m3":"mét khối", "kg":"ki lô gam", "g":"gam", "mg":"mi li gam", "tấn":"tấn",
    "°c":"độ xê", "độ c":"độ xê", "°f":"độ ép", "mmhg":"mi li mét thủy ngân",
    "l":"lít", "lít":"lít", "ml":"mi li lít", "v":"vôn", "kv":"ki lô vôn",
    "mv":"mi li vôn", "a":"ampe", "ma":"mi li ampe", "w":"oát", "kw":"ki lô oát",
    "mw":"mê ga oát", "db":"đề xi ben", "ms":"mi li giây", "s":"giây", "giây":"giây",
    "phút":"phút", "giờ":"giờ", "ppm":"phần triệu", "pa":"pascal", "kpa":"ki lô pascal",
    "mpa":"mê ga pascal", "mbps":"mê ga bit trên giây", "gbps":"gi ga bit trên giây",
    "tb":"tê ra bai", "gb":"gi ga bai", "mb":"mê ga bai", "bit":"bit", "byte":"byte",
}
ABBREVIATIONS = {
    "pgs.ts":"phó giáo sư tiến sĩ", "pgs ts":"phó giáo sư tiến sĩ", "pgs.t s":"phó giáo sư tiến sĩ",
    "gs.ts":"giáo sư tiến sĩ", "gs ts":"giáo sư tiến sĩ", "pgs":"phó giáo sư",
    "gs":"giáo sư", "ts":"tiến sĩ", "th.s":"thạc sĩ", "ths":"thạc sĩ",
    "bs":"bác sĩ", "ncs":"nghiên cứu sinh", "ai":"ây ai", "cpu":"xê pê u",
    "ram":"ram", "bts":"bê tê ét", "evn":"e vê en", "rf":"e rờ ép",
    "tts":"ti ti ét", "qcvn":"quy chuẩn Việt Nam", "t cvn":"tiêu chuẩn Việt Nam",
}
DATE_CUES = re.compile(r"\b(?:ngày|hôm|tháng|năm|lúc|vào|từ|đến|sáng|chiều|tối|đêm|thứ)\b", re.I)
MATH_CUES = re.compile(r"\b(?:phương trình|biểu thức|phép tính|nghiệm|định lý|tính toán|kết quả phép|công thức toán)\b", re.I)
VERSION_CUES = re.compile(r"\b(?:ios|ipados|android|phiên bản|bản cập nhật|version|ver\.?|firmware)\b", re.I)

def under_100(n):
    if n < 10: return DIGITS[n]
    if n < 20: return "mười" + ("" if n == 10 else " " + ("lăm" if n % 10 == 5 else DIGITS[n % 10]))
    t, o = divmod(n, 10)
    return DIGITS[t] + " mươi" + ("" if not o else " mốt" if o == 1 else " lăm" if o == 5 else " " + DIGITS[o])

def under_1000(n):
    if n < 100: return under_100(n)
    h, rem = divmod(n, 100)
    out = DIGITS[h] + " trăm"
    if rem:
        out += " lẻ " + DIGITS[rem] if rem < 10 else " " + under_100(rem)
    return out

def integer_words(value):
    n = int(value)
    if n < 0: return "âm " + integer_words(-n)
    if n < 1000: return under_1000(n)
    parts = []
    for base, name in ((10**12,"nghìn tỷ"),(10**9,"tỷ"),(10**6,"triệu"),(1000,"nghìn")):
        if n >= base:
            q, n = divmod(n, base)
            parts.extend([integer_words(q), name])
    if n: parts.append(under_1000(n))
    return " ".join(parts)

def read_number(s, decimal_comma=True):
    s = str(s).strip().replace(" ", "").replace("\u00a0", "")
    s = re.sub(r"[.,]$", "", s)
    if not s: return ""
    # Vietnamese prose usually uses comma for decimals and period for grouping.
    if "," in s:
        a, b = s.split(",", 1)
        a = a.replace(".", "")
        if b.isdigit(): return integer_words(a or 0) + " phẩy " + " ".join(DIGITS[int(ch)] for ch in b)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):
        return integer_words(s.replace(".", ""))
    if re.fullmatch(r"\d+\.\d+", s):
        a, b = s.split(".", 1)
        return integer_words(a) + " phẩy " + " ".join(DIGITS[int(ch)] for ch in b)
    if re.fullmatch(r"-?\d+", s): return integer_words(s)
    return s

def date_words(token):
    s = re.sub(r"(?i)^ngày\s+", "", str(token).strip())
    m = re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})", s)
    if m: return f"ngày {integer_words(m[1])} tháng {integer_words(m[2])} năm {integer_words(m[3])}"
    m = re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})", s)
    if m: return f"ngày {integer_words(m[1])} tháng {integer_words(m[2])}"
    m = re.fullmatch(r"(\d{1,2})/(\d{4})", s)
    if m: return f"tháng {integer_words(m[1])} năm {integer_words(m[2])}"
    m = re.fullmatch(r"(\d{4})", s)
    if m: return "năm " + integer_words(m[1])
    return "ngày " + s

def time_words(token):
    s = str(token).strip().lower()
    m = re.fullmatch(r"(\d{1,2}):(\d{2})(?::(\d{2}))?", s)
    if m:
        out = integer_words(m[1]) + " giờ " + integer_words(m[2]) + " phút"
        if m[3]: out += " " + integer_words(m[3]) + " giây"
        return out
    m = re.fullmatch(r"(\d{1,2})h(\d{1,2})?", s)
    if m:
        out = integer_words(m[1]) + " giờ"
        if m[2]: out += " " + integer_words(m[2]) + " phút"
        return out
    m = re.fullmatch(r"(\d{1,2})\s*giờ(?:\s*(\d{1,2})\s*phút)?", s)
    if m:
        out = integer_words(m[1]) + " giờ"
        if m[2]: out += " " + integer_words(m[2]) + " phút"
        return out
    return read_number(s)

def speak_code(token):
    out=[]
    for ch in str(token):
        if ch.isdigit(): out.append(DIGITS[int(ch)])
        elif ch.isalpha(): out.append(LETTER_NAMES.get(ch.upper(), ch.lower()))
        elif ch in "-_/.": out.append("gạch ngang" if ch in "-_" else "gạch chéo" if ch=="/" else "chấm")
    return " ".join(out)

def unit_words(unit):
    return UNITS.get(str(unit).strip().lower(), str(unit).strip())

def numeric_with_unit(token):
    s=str(token).strip()
    range_m=re.fullmatch(r"\s*(\d[\d.,]*)\s*[-–]\s*(\d[\d.,]*)\s*(.+?)\s*",s)
    if range_m:
        a,b,u=range_m.groups()
        return f"{read_number(a)} đến {read_number(b)} {unit_words(u)}"
    m=re.fullmatch(r"\s*(\d[\d.,]*)\s*(.+?)\s*",s)
    if m: return f"{read_number(m[1])} {unit_words(m[2])}"
    return s

def math_words(token):
    s=str(token).strip().rstrip(".,;:!?)]}")
    # Numeric ranges are not math expressions; read them as a range and relabel separately.
    m=re.fullmatch(r"(\d[\d.,]*)\s*[-–]\s*(\d[\d.,]*)",s)
    if m: return f"từ {read_number(m[1])} đến {read_number(m[2])}"
    m=re.fullmatch(r"(\d+)\s*/\s*(\d+)",s)
    if m: return f"{integer_words(m[1])} phần {integer_words(m[2])}"
    s=s.replace("√", " căn bậc hai của ").replace("π", " pi ")
    s=re.sub(r"(?<=\d)\s*x\s*(?=\d)"," nhân ",s,flags=re.I)
    ops={"+":" cộng ","−":" trừ ","-":" trừ ","×":" nhân ","÷":" chia ","=":" bằng ","≤":" nhỏ hơn hoặc bằng ","≥":" lớn hơn hoặc bằng ","<":" nhỏ hơn ",">":" lớn hơn ","≈":" xấp xỉ ","≠":" khác ","^":" mũ "}
    for a,b in ops.items(): s=s.replace(a,b)
    s=re.sub(r"\d+(?:[.,]\d+)?",lambda m:read_number(m.group()),s)
    return re.sub(r"\s+"," ",s).strip()

def clean_and_label(row):
    token=str(row["token"]).strip()
    cls=str(row["token_class"]).strip()
    sentence=str(row["raw_sentence"])
    lower=sentence.lower()

    # Repair high-confidence extraction errors before generating the spoken form.
    if cls in ("DATE","DECIMAL") and re.fullmatch(r"\d{1,2}\.\d{1,2}",token) and VERSION_CUES.search(sentence):
        cls="IDENTIFIER"  # e.g. iOS 27.3, not a calendar date/decimal
    if cls=="MEASURE" and re.fullmatch(r"[2-6]G",token,re.I):
        cls="IDENTIFIER"  # mobile-network generation labels, not a measurement
    if cls=="MATH" and re.fullmatch(r"\d[\d.,]*\s*[-–]\s*\d[\d.,]*[.,)]?",token):
        core=token.rstrip(".,)")
        if not MATH_CUES.search(sentence): cls="CARDINAL"
    if cls=="DATE" and re.fullmatch(r"\d{1,2}\s*[-–]\s*\d{1,2}",token):
        if not DATE_CUES.search(sentence): cls="CARDINAL"
    if cls=="ABBREVIATION" and token.casefold()=="ai" and re.search(r"\bAi Cập\b",sentence):
        cls="CARDINAL"  # non-acronym word; remains flagged for review

    row["token_class"]=cls
    if cls=="CARDINAL": target=read_number(token)
    elif cls=="IDENTIFIER": target=speak_code(token)
    elif cls=="DATE": target=date_words(token)
    elif cls=="TIME": target=time_words(token)
    elif cls=="DECIMAL": target=read_number(token)
    elif cls=="PERCENT":
        m=re.fullmatch(r"\s*(\d[\d.,]*)\s*[-–]\s*(\d[\d.,]*)\s*%\s*",token)
        target=(f"{read_number(m[1])} đến {read_number(m[2])} phần trăm" if m else read_number(token.rstrip("% "))+" phần trăm")
    elif cls in ("MEASURE","FREQUENCY"): target=numeric_with_unit(token)
    elif cls=="ABBREVIATION":
        key=token.lower().replace(".", "").strip()
        target=ABBREVIATIONS.get(key, speak_code(token))
    elif cls=="MATH": target=math_words(token)
    else: target=token

    # Context-aware date wording: avoid doubling an existing "ngày" in a full-sentence use.
    row["normalized_text"]=target.strip()
    row["manual_review_status"]="AUTO_LABELED_NEEDS_REVIEW"
    row["normalization_status"]="AUTO_RULE_NEEDS_REVIEW"
    return row

def main():
    # Keep Vietnamese status messages usable in Windows terminals using cp1252.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not INPUT.exists(): raise FileNotFoundError(INPUT)
    df=pd.read_csv(INPUT,encoding="utf-8-sig",keep_default_na=False)
    required={"raw_sentence","token","token_class","source_url","normalized_text"}
    missing=required-set(df.columns)
    if missing: raise ValueError(f"Thiếu cột: {sorted(missing)}")
    before=len(df)
    # Deduplicate exact candidate rows and whitespace/case-normalized duplicates.
    df["_sent_key"]=df["raw_sentence"].astype(str).str.casefold().str.replace(r"\W+"," ",regex=True).str.strip()
    df["_token_key"]=df["token"].astype(str).str.casefold().str.strip()
    df=df.drop_duplicates(subset=["_sent_key","_token_key","token_class"],keep="first").copy()
    rows=[clean_and_label(r) for r in df.to_dict("records")]
    out=pd.DataFrame(rows).drop(columns=["_sent_key","_token_key"],errors="ignore")
    if out["normalized_text"].astype(str).str.strip().eq("").any():
        raise RuntimeError("Có normalized_text rỗng sau khi xử lý")
    tmp=OUTPUT.with_suffix(".tmp")
    out.to_csv(tmp,index=False,encoding="utf-8-sig")
    tmp.replace(OUTPUT)
    print("Dataset cập nhật:",OUTPUT)
    print("Số mẫu trước/sau khử trùng:",before,"/",len(out))
    print("Phân bố lớp sau sửa nhãn:\n",out["token_class"].value_counts().sort_index().to_string())
    print("Ô normalized_text trống:",int(out["normalized_text"].astype(str).str.strip().eq("").sum()))
    print("Tất cả nhãn được đánh dấu AUTO_RULE_NEEDS_REVIEW; cần kiểm tra thủ công trước khi coi là gold.")

if __name__=="__main__": main()
