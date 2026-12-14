#!/usr/bin/env python3
"""Merge the content/batch-*.json files into data/words.json.

This is a development helper.  It:
  * validates required fields and duplicate words
  * refreshes word and phrase IPA from CMUdict when possible
  * writes data/word-bank-report.json with warnings

Run:
    python scripts/build_bank.py
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

from ipa import CMUDict

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "content"
DATA = ROOT / "data"
FIELDS = [
    "word", "ipa", "pos", "meaning", "root", "root_parts",
    "root_note", "phrase", "phrase_ipa", "phrase_cn", "level",
]

BATCH_ROOTS = {
    1: ["spect", "vis/vid", "aud", "dict", "loqu/locut", "scrib/script", "graph", "phon", "log", "liter"],
    2: ["port", "fer", "duc/duct", "mit/miss", "ject", "tract", "pel/puls", "press", "ten/tain", "cap/cept/ceive"],
    3: ["struct", "form", "morph", "fac/fect", "cre/cret", "gen", "nat", "par", "pos/pon", "sum/sumpt"],
    4: ["man", "ped/pod", "corp", "dent", "derm", "cardi", "bio", "viv/vit", "mort", "anim"],
    5: ["psych", "soph", "phil", "theo", "arch", "cracy/crat", "geo", "terr", "aqu", "hydr"],
    6: ["mar", "sol", "lun", "astro", "cosm", "chron", "tempor", "ann/enn", "noct/nox", "path"],
    7: ["sens/sent", "cur", "pre", "post", "ante", "retro", "pro", "re", "sub", "super"],
    8: ["trans", "inter", "intra", "extra", "circum", "contra", "anti", "syn/sym", "dia", "para"],
    9: ["meta", "hyper", "hypo", "mono", "bi", "tri", "multi", "semi", "equ", "omni"],
    10: ["bene", "mal", "magn", "min", "micro", "macro", "cred", "fid", "tend/tens", "vert/vers"],
    11: ["flect/flex", "rupt", "fract/frag", "junct", "sect", "cid/cis", "grad/gress", "sequ/secut", "flu/flux", "voc/vok"],
    12: ["nom/nym", "clam/claim", "tact/tang", "manu", "bell", "pac", "jud/jur", "test", "fort", "val"],
}

# A few words are absent from CMUdict; keep their transcriptions consistent
# with the General American style used elsewhere in the bank.
MANUAL_IPA = {
    "sophistry": ("/ˈsɑfɪstri/", "/hɪz ˈɑrɡjəmənt ɪz pjʊr ˈsɑfɪstri/"),
    "bibliophile": ("/ˈbɪbliəfaɪl/", "/əz ə ˈbɪbliəfaɪl hi baɪz oʊld bʊks/"),
    "parasol": ("/ˈpærəsɔl/", "/ʃi ˈkærid ə ˈpærəsɔl tə ðə bitʃ/"),
    "nocturne": ("/ˈnɑktɝn/", "/ʃi pleɪd ə ˈdʒɛntəl ˈnɑktɝn ɑn ðə piˈænoʊ/"),
    "intranet": ("/ˈɪntrənet/", "/ɔl ðə faɪlz ɑr stɔrd ɑn ðə ˈkʌmpəni ˈɪntrənet/"),
    "semicircle": ("/ˈsɛmisɝkəl/", "/ðə ˈtʃɛrz wər əˈreɪndʒd ɪn ə ˈsɛmisɝkəl/"),
    "semicolon": ("/ˌsɛmiˈkoʊlən/", "/ˈjuz ə ˌsɛmiˈkoʊlən tə ˈdʒɔɪn ˈtu ˈklɔzɪz/"),
    "macroscopic": ("/ˌmækrəˈskɑpɪk/", "/ðə ˈdifɛkt ɪz ˈvɪzəbəl æt ə ˌmækrəˈskɑpɪk ˈlɛvəl/"),
    "macrocosm": ("/ˈmækrəkɑzəm/", "/ðə ˈpoʊət sɔ ðə ˈmækrəkɑzəm ɪn ə ɡreɪn əv sænd/"),
}


def clean(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", default=str(WORK))
    parser.add_argument("--cmudict", default=str(DATA / "cmudict.dict"))
    parser.add_argument("--output", default=str(DATA / "words.json"))
    parser.add_argument("--include-basic", action="store_true", help="also keep CET4 basic words")
    args = parser.parse_args()

    dictionary: CMUDict | None = None
    cmu_path = Path(args.cmudict)
    if cmu_path.exists():
        dictionary = CMUDict(cmu_path)
    else:
        print(f"! CMUdict not found, keeping supplied IPA: {cmu_path}")

    batches = sorted(Path(args.input_dir).glob("batch-*.json")) + sorted(
        Path(args.input_dir).glob("exam-batch-*.json")
    )
    if not batches:
        raise SystemExit("No batch files found in content/")

    all_words: list[dict] = []
    seen: set[str] = set()
    duplicates: list[str] = []
    reports: list[dict] = []
    ipa_updated = 0
    phrase_ipa_updated = 0
    phrase_missing: list[dict] = []

    for path in batches:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"! {path.name}: invalid JSON: {exc}")
            continue
        if not isinstance(data, list):
            print(f"! {path.name}: expected a JSON array")
            continue
        is_exam = path.name.startswith("exam-batch-")
        batch_num = int(re.search(r"(\d+)", path.stem).group(1))
        families = [] if is_exam else BATCH_ROOTS.get(batch_num, [])
        clean_rows: list[dict] = []
        missing_fields: set[str] = set()
        bad_ipa: list[str] = []
        for row_index, row in enumerate(data):
            if not isinstance(row, dict):
                continue
            word = clean(row.get("word", "")).lower()
            if not word:
                continue
            family = clean(row.get("root_family", ""))
            if not family and families:
                family = families[min(row_index // 3, len(families) - 1)]
            if word in seen:
                duplicates.append(word)
                continue
            seen.add(word)
            for field in FIELDS:
                if field not in row or row[field] in (None, "", []):
                    missing_fields.add(field)
            row = dict(row)
            row["word"] = word
            if family:
                row["root_family"] = family
            exam = clean(row.get("exam", ""))
            if exam in {"考研", "雅思", "托福"}:
                row["exam"] = exam
                row["exam_tags"] = [exam]
                row["level"] = exam
            else:
                level = clean(row.get("level", ""))
                if level == "考研":
                    row["exam_tags"] = ["考研"]
                elif level == "雅思":
                    row["exam_tags"] = ["雅思", "托福"]
                elif level == "CET6":
                    row["exam_tags"] = ["考研", "雅思", "托福"]
                else:
                    row["exam_tags"] = []
            row["ipa"] = clean(row.get("ipa", ""))
            row["phrase_ipa"] = clean(row.get("phrase_ipa", ""))
            if not re.match(r"^/.+/$", row["ipa"]):
                bad_ipa.append(word)
            if not isinstance(row.get("root_parts"), list):
                row["root_parts"] = []
            if dictionary:
                ipa = dictionary.word(word)
                if ipa:
                    if row["ipa"] != ipa:
                        row["ipa"] = ipa
                        ipa_updated += 1
                phrase_ipa, missing = dictionary.phrase(clean(row.get("phrase", "")))
                if not missing:
                    if row["phrase_ipa"] != phrase_ipa:
                        row["phrase_ipa"] = phrase_ipa
                        phrase_ipa_updated += 1
                else:
                    phrase_missing.append({"word": word, "missing": missing, "phrase": row.get("phrase", "")})
            if word in MANUAL_IPA:
                row["ipa"], row["phrase_ipa"] = MANUAL_IPA[word]
            clean_rows.append(row)
            all_words.append(row)
        reports.append(
            {
                "batch": path.name,
                "count": len(clean_rows),
                "exam": path.name.startswith("exam-batch-"),
                "missing_fields": sorted(missing_fields),
                "bad_ipa": bad_ipa,
            }
        )

    # Sort roots into a stable, readable order but keep the original bank order
    # inside each root.  The site's make_deck() handles daily mixing.
    grouped: "OrderedDict[str, list[dict]]" = OrderedDict()
    for row in all_words:
        root = clean(row.get("root_family") or re.split(r"[；;]", clean(row.get("root", "")))[0]).lower()
        grouped.setdefault(root, []).append(row)
    ordered = [row for rows in grouped.values() for row in rows]
    if not args.include_basic:
        ordered = [row for row in ordered if row.get("exam_tags")]

    output = Path(args.output)
    output.write_text(json.dumps(ordered, ensure_ascii=False, indent=2), encoding="utf-8")

    levels = Counter(row.get("level", "") for row in ordered)
    roots = Counter(clean(row.get("root_family") or re.split(r"[；;]", clean(row.get("root", "")))[0]) for row in ordered)
    report = {
        "total": len(ordered),
        "roots": len(roots),
        "duplicates": duplicates,
        "ipa_updated": ipa_updated,
        "phrase_ipa_updated": phrase_ipa_updated,
        "phrase_missing": phrase_missing,
        "levels": dict(levels),
        "root_counts": dict(roots),
        "batches": reports,
    }
    (DATA / "word-bank-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"words: {len(ordered)}")
    print(f"roots: {len(roots)}")
    print(f"duplicates: {len(duplicates)} {duplicates[:10]}")
    print(f"ipa refreshed: {ipa_updated}; phrase ipa refreshed: {phrase_ipa_updated}")
    print(f"phrases with unknown words: {len(phrase_missing)}")
    for item in phrase_missing[:8]:
        print(f"  - {item['word']}: {item['missing']} :: {item['phrase']}")
    print(f"wrote: {output}")
    print(f"report: {DATA / 'word-bank-report.json'}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
