"""Train the contextual classifier using only the training templates."""
import csv
import json
from pathlib import Path
from context_classifier import MODEL, train

DATA = Path(__file__).resolve().parents[1] / "01_Dataset" / "normalization_dataset.csv"
with DATA.open(encoding="utf-8-sig", newline="") as f:
    model = train(list(csv.DictReader(f)))
MODEL.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")
print("Đã lưu mô hình:", MODEL, model["docs"])
