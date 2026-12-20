"""Small multinomial Naive Bayes classifier for ambiguous d.m tokens."""
import json
import math
import re
from collections import Counter
from pathlib import Path

MODEL = Path(__file__).with_name("context_model.json")
LABELS = ("DATE", "DECIMAL")
DATE_WORDS = ("lịch", "ngày", "mốc", "hẹn", "họp", "buổi", "hồ sơ", "bàn giao", "kiểm tra", "hiệu chuẩn", "ca trực")
NUMBER_WORDS = ("số thập phân", "hệ số", "sai số", "trung bình", "nhiệt độ", "phép tính", "phép chia", "phương trình", "giá trị", "hiệu dụng", "mô hình")


def features(sentence, token):
    # Exclude the token itself so the classifier learns surrounding language.
    context = sentence.casefold().replace(token.casefold(), " ", 1)
    words = re.findall(r"[^\W\d_]+", context, re.UNICODE)
    result = ["w:" + w for w in words]
    result += ["b:" + a + "_" + b for a, b in zip(words, words[1:])]
    if any(w in context for w in DATE_WORDS):
        result.extend(["cue:date"] * 3)
    if any(w in context for w in NUMBER_WORDS):
        result.extend(["cue:number"] * 3)
    return result


def train(rows):
    counts = {label: Counter() for label in LABELS}
    docs = Counter()
    for row in rows:
        label = row["token_class"]
        if label not in LABELS or row["split"] != "train" or not re.fullmatch(r"\d{1,2}\.\d{1,2}", row["token"]):
            continue
        counts[label].update(features(row["raw_sentence"], row["token"]))
        docs[label] += 1
    vocab = set().union(*(set(c) for c in counts.values()))
    return {"labels": list(LABELS), "docs": dict(docs), "counts": {k: dict(v) for k, v in counts.items()}, "vocab_size": len(vocab)}


def predict(sentence, token, model):
    fs = features(sentence, token)
    vocab = set().union(*(set(c) for c in model["counts"].values()))
    scores = {}
    for label in LABELS:
        counts = model["counts"][label]
        total = sum(counts.values()) + model["vocab_size"]
        score = math.log((model["docs"].get(label, 0) + 1) / (sum(model["docs"].values()) + len(LABELS)))
        for f in fs:
            if f in vocab:
                score += math.log((counts.get(f, 0) + 1) / total)
        scores[label] = score
    return max(scores, key=scores.get)


def load():
    if not MODEL.exists():
        return None
    return json.loads(MODEL.read_text(encoding="utf-8"))
