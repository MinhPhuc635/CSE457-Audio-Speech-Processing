"""Export the 30 examples inspected during the preliminary assisted review."""
import csv
from pathlib import Path

root = Path(__file__).resolve().parent
notes = {
    "CARDINAL": "Đối chiếu số nguyên và các hàng đọc.",
    "IDENTIFIER": "Đọc mã theo từng ký tự, giữ số không đầu.",
    "DATE": "Đối chiếu ngày, tháng và năm nếu có.",
    "TIME": "Đối chiếu giờ và phút, giữ mốc giờ không.",
    "DECIMAL": "Đọc phần lẻ như số nguyên theo quy ước.",
    "PERCENT": "Đọc số rồi thêm phần trăm.",
    "MEASURE": "Đối chiếu giá trị và cách đọc đơn vị.",
    "FREQUENCY": "Đối chiếu tiền tố đơn vị héc.",
    "ABBREVIATION": "Đối chiếu cách mở rộng viết tắt theo từ điển.",
    "MATH": "Đối chiếu toán tử và tên biến hoặc tập số.",
}
with (root / "normalization_dataset.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = [r for r in csv.DictReader(f) if r["manual_review_status"] == "REVIEWED_ASSISTED"]
with (root / "review_sample.csv").open("w", encoding="utf-8-sig", newline="") as f:
    fields = ["record_id", "raw_sentence", "token", "token_class", "normalized_text", "review_note"]
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    for r in sorted(rows, key=lambda x: x["record_id"]):
        w.writerow({**r, "review_note": notes[r["token_class"]]})
print("Đã xuất", len(rows), "mẫu rà soát sơ bộ.")
