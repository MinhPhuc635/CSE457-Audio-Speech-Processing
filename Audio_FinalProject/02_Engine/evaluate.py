"""Evaluate token recognition and verbalization on held-out templates."""
import csv
import json
from collections import Counter
from pathlib import Path
from context_classifier import load, predict
from normalization_engine import normalize_text, normalize_token

ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "01_Dataset" / "normalization_dataset.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
test = [r for r in rows if r["split"] == "test"]
counts = Counter()
errors = []
model = load()
for r in test:
    result = normalize_text(r["raw_sentence"])
    def same_token(t):
        if r["token_class"] == "ABBREVIATION":
            return t["token"].rstrip(".") == r["token"].rstrip(".")
        return t["token"] == r["token"]
    found = [t for t in result["tokens"] if same_token(t)]
    recognized = any(t["class"] == r["token_class"] for t in found)
    spoken = normalize_token(r["token"], r["token_class"])
    exact = spoken == r["normalized_text"]
    counts[(r["token_class"], "rows")] += 1
    counts[(r["token_class"], "recognized")] += recognized
    counts[(r["token_class"], "exact")] += exact
    if not recognized or not exact:
        errors.append({**r, "engine_token_reading": spoken, "recognized": str(recognized),
                       "detected": repr([(t["token"], t["class"]) for t in result["tokens"]])})
    if r["token_class"] in ("DATE", "DECIMAL") and len(r["token"]) <= 5 and "." in r["token"]:
        import re
        if re.fullmatch(r"\d{1,2}\.\d{1,2}", r["token"]) and 1 <= int(r["token"].split(".")[0]) <= 31 and 1 <= int(r["token"].split(".")[1]) <= 12:
            counts[("CLASSIFIER", "rows")] += 1
            counts[("CLASSIFIER", "exact")] += predict(r["raw_sentence"], r["token"], model) == r["token_class"]
print("Lớp | Số mẫu | Nhận diện đúng | Cách đọc khớp")
for cls in sorted({r["token_class"] for r in test}):
    print(cls, counts[(cls, "rows")], counts[(cls, "recognized")], counts[(cls, "exact")], sep=" | ")
print("CLASSIFIER", counts[("CLASSIFIER", "rows")], counts[("CLASSIFIER", "exact")], sep=" | ")
out = ROOT / "05_Report_Docs" / "evaluation_errors.csv"
if errors:
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(errors[0]))
        w.writeheader()
        w.writerows(errors)
print("Số dòng có lỗi nhận diện hoặc cách đọc:", len(errors))
summary = {
    "test_rows": len(test),
    "recognition_correct": sum(counts[(c, "recognized")] for c in {r["token_class"] for r in test}),
    "token_reading_exact_given_class": sum(counts[(c, "exact")] for c in {r["token_class"] for r in test}),
    "classifier_rows": counts[("CLASSIFIER", "rows")],
    "classifier_correct": counts[("CLASSIFIER", "exact")],
    "per_class": {c: {k: counts[(c, k)] for k in ("rows", "recognized", "exact")}
                  for c in sorted({r["token_class"] for r in test})},
    "scope": "Held-out controlled templates. Reading exact match uses the supplied class."
}
(ROOT / "05_Report_Docs" / "evaluation_summary.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
