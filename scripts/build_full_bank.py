#!/usr/bin/env python3
"""Merge official/full exam lists into data/words.json.

Sources (downloaded separately into .vendor/full-lists):
  - NETEM_full.json: 2026 考研英语大纲 5530 词
  - CET6_T.json:    六级核心词
  - TOEFL_3_T.json: 托福词表
  - IELTS_3_T.json: 雅思词表

Existing data/words.curated-532.json keeps the 532 hand-written full entries
(root + phrase + IPA).  New words are marked:
  full    -> root + phrase + IPA complete
  partial -> has a real example from NETEM, root still missing
  basic   -> word + IPA + meaning only; root/phrase to be filled later
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ipa import CMUDict  # noqa: E402

DATA = ROOT / "data"
VENDOR = ROOT.parent / ".vendor" / "full-lists"
CURATED = DATA / "words.curated-532.json"
OUTPUT = DATA / "words.json"
CMU = DATA / "cmudict.dict"

# Basic function words are technically in the 5530 list but are poor daily
# vocabulary items.  Keep the exam list useful.
STOP = {
    "the", "a", "an", "be", "to", "of", "and", "in", "that", "for", "it",
    "as", "with", "is", "was", "are", "were", "on", "by", "at", "from",
    "or", "but", "not", "this", "these", "those", "he", "she", "they",
    "we", "you", "i", "his", "her", "their", "our", "its", "my", "your",
    "do", "does", "did", "have", "has", "had", "will", "would", "can",
    "could", "may", "might", "must", "shall", "should", "there", "here",
    "who", "whom", "whose", "which", "what", "when", "where", "why", "how",
}


def clean(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def normalize_word(value: object) -> str:
    word = clean(value).lower().replace("’", "'")
    if " " in word:
        return ""
    word = re.sub(r"[^a-z'-]", "", word)
    if not word or word in STOP or len(word) > 28:
        return ""
    return word


def wrap_ipa(value: object) -> str:
    value = clean(value).replace("[", "").replace("]", "")
    value = value.split(";")[0].strip()
    if not value or value in {"—", "-"}:
        return ""
    if not value.startswith("/"):
        value = "/" + value
    if not value.endswith("/"):
        value = value + "/"
    return value


def first_meaning(value: object, limit: int = 80) -> str:
    if isinstance(value, list):
        text = "；".join(clean(x) for x in value if clean(x))
    else:
        text = clean(value)
    text = re.sub(r"\s+", " ", text)
    return text[:limit]


def guess_pos(value: object) -> str:
    raw = " ".join(value) if isinstance(value, list) else str(value or "")
    match = re.search(r"\b(n|v|vt|vi|adj|adv|prep|conj|pron|num|art|int)\.", raw, re.I)
    return (match.group(0).lower() if match else "n.")


def main() -> None:
    dictionary = CMUDict(CMU) if CMU.exists() else None
    curated = json.loads(CURATED.read_text(encoding="utf-8"))
    by_word: dict[str, dict] = {}

    for row in curated:
        word = normalize_word(row.get("word"))
        if not word:
            continue
        row = dict(row)
        row["word"] = word
        row["content_status"] = "full"
        row.setdefault("exam_tags", [])
        by_word[word] = row

    netem_path = VENDOR / "NETEM_full.json"
    netem = []
    if netem_path.exists():
        raw = json.loads(netem_path.read_text(encoding="utf-8"))
        netem = next(iter(raw.values()))

    netem_count = 0
    for item in netem:
        word = normalize_word(item.get("单词"))
        if not word:
            continue
        if word in by_word:
            row = by_word[word]
            if "考研" not in row.get("exam_tags", []):
                row.setdefault("exam_tags", []).append("考研")
            continue
        ipa = (dictionary.word(word) if dictionary else None) or wrap_ipa(item.get("英式音标"))
        meaning = first_meaning(item.get("释义"))
        phrase = clean(item.get("例句"))
        phrase_cn = clean(item.get("例句翻译"))
        phrase_ipa = ""
        if dictionary and phrase:
            candidate, missing = dictionary.phrase(phrase)
            if not missing:
                phrase_ipa = candidate
        by_word[word] = {
            "word": word,
            "ipa": ipa or "/—/",
            "pos": "n.",
            "meaning": meaning or "—",
            "root": "",
            "root_parts": [],
            "root_note": "",
            "phrase": phrase,
            "phrase_ipa": phrase_ipa,
            "phrase_cn": phrase_cn,
            "level": "考研",
            "exam_tags": ["考研"],
            "root_family": "base:" + word,
            "content_status": "partial" if phrase else "basic",
        }
        netem_count += 1

    sources = [
        ("CET6_T.json", "CET6", "CET6"),
        ("TOEFL_3_T.json", "托福", "托福"),
        ("IELTS_3_T.json", "雅思", "雅思"),
    ]
    added = Counter()
    for filename, label, level in sources:
        path = VENDOR / filename
        if not path.exists():
            print(f"! missing {path}")
            continue
        items = json.loads(path.read_text(encoding="utf-8"))
        for item in items:
            word = normalize_word(item.get("name"))
            if not word:
                continue
            if word in by_word:
                tags = by_word[word].setdefault("exam_tags", [])
                if label not in tags:
                    tags.append(label)
                continue
            ipa = wrap_ipa(item.get("usphone")) or (dictionary.word(word) if dictionary else None) or "/—/"
            meaning = first_meaning(item.get("trans"))
            by_word[word] = {
                "word": word,
                "ipa": ipa,
                "pos": guess_pos(item.get("trans")),
                "meaning": meaning or "—",
                "root": "",
                "root_parts": [],
                "root_note": "",
                "phrase": "",
                "phrase_ipa": "",
                "phrase_cn": "",
                "level": level,
                "exam_tags": [label],
                "root_family": "base:" + word,
                "content_status": "basic",
            }
            added[label] += 1

    # Keep the priority order: full -> partial -> basic.  select_words() also
    # sorts by content_status, but a stable file makes inspection easier.
    rank = {"full": 0, "partial": 1, "basic": 2}
    rows = sorted(by_word.values(), key=lambda r: (rank.get(r.get("content_status"), 9), r["word"]))

    OUTPUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    status = Counter(r["content_status"] for r in rows)
    tags = Counter(t for r in rows for t in r.get("exam_tags", []))
    report = {
        "total": len(rows),
        "status": dict(status),
        "exam_tags": dict(tags),
        "netem_added": netem_count,
        "qwerty_added": dict(added),
    }
    (DATA / "full-bank-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"wrote {OUTPUT}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
