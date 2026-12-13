"""Small CMUdict -> IPA helper used while building the word bank.

The published site does not need this module: every word in data/words.json
already carries its final IPA.  It is kept so the bank can be regenerated or
extended without hand-editing phonetics.

Usage:
    python scripts/ipa.py "a different aspect of the problem"
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

VOWELS = {"AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY", "IH", "IY", "OW", "OY", "UH", "UW"}

# ARPAbet -> IPA.  Stress is handled separately.
PHONES = {
    "AA": "ɑ", "AE": "æ", "AH": "ʌ", "AO": "ɔ", "AW": "aʊ", "AY": "aɪ",
    "B": "b", "CH": "tʃ", "D": "d", "DH": "ð", "EH": "ɛ", "ER": "ɝ",
    "EY": "eɪ", "F": "f", "G": "ɡ", "HH": "h", "IH": "ɪ", "IY": "i",
    "JH": "dʒ", "K": "k", "L": "l", "M": "m", "N": "n", "NG": "ŋ",
    "OW": "oʊ", "OY": "ɔɪ", "P": "p", "R": "r", "S": "s", "SH": "ʃ",
    "T": "t", "TH": "θ", "UH": "ʊ", "UW": "u", "V": "v", "W": "w",
    "Y": "j", "Z": "z", "ZH": "ʒ",
    # A few extensions occasionally present in CMUdict-derived files.
    "AX": "ə", "DX": "ɾ", "EL": "l̩", "EM": "m̩", "EN": "n̩",
}

# Onsets that may legally begin an English syllable.  Used only to decide
# where the boundary falls between two vowels; no dots are printed.
ONSETS = {
    "b", "d", "f", "ɡ", "h", "j", "k", "l", "m", "n", "p", "r", "s", "t",
    "v", "w", "z", "ʃ", "ʒ", "θ", "ð", "tʃ", "dʒ",
    "pl", "pr", "bl", "br", "tr", "dr", "kl", "kr", "ɡl", "ɡr", "fl", "fr",
    "θr", "ʃr", "sl", "sw", "sp", "st", "sk", "sm", "sn", "sf", "tw", "dw",
    "kw", "ɡw", "spl", "spr", "str", "skr", "skw", "spj", "stj", "skj",
    "pj", "bj", "fj", "vj", "mj", "kj", "ɡj", "hj", "lj", "nj", "rj", "sj",
    "zj", "tj", "dj",
}


def _base(phone: str) -> str:
    return phone[:-1] if phone and phone[-1].isdigit() else phone


def _stress(phone: str) -> int:
    return int(phone[-1]) if phone and phone[-1].isdigit() else 0


def _vowel_ipa(phone: str) -> str:
    base, stress = _base(phone), _stress(phone)
    if base == "AH":
        return "ə" if stress == 0 else "ʌ"
    if base == "ER":
        return "ɚ" if stress == 0 else "ɝ"
    return PHONES.get(base, base.lower())


def _syllables(phones: list[str]) -> list[list[str]]:
    """Split a phoneme list at the maximal legal onset between vowels."""
    vowel_idx = [i for i, p in enumerate(phones) if _base(p) in VOWELS]
    if not vowel_idx:
        return [phones]

    bounds = [0]
    for left, right in zip(vowel_idx, vowel_idx[1:]):
        cluster = phones[left + 1:right]
        # Find the longest suffix of the inter-vowel cluster that is a legal
        # onset.  Everything before it is the previous syllable's coda.
        split = 0
        for size in range(len(cluster), 0, -1):
            candidate = "".join(PHONES.get(_base(p), _base(p).lower()) for p in cluster[-size:])
            if candidate in ONSETS:
                split = len(cluster) - size
                break
        bounds.append(left + 1 + split)
    bounds.append(len(phones))

    return [phones[bounds[i]:bounds[i + 1]] for i in range(len(bounds) - 1)]


def phones_to_ipa(phones: list[str]) -> str:
    syllables = _syllables(phones)
    out: list[str] = []
    for syl in syllables:
        stress = max((_stress(p) for p in syl if _base(p) in VOWELS), default=0)
        mark = ""
        if len(syllables) > 1 and stress == 1:
            mark = "ˈ"
        elif len(syllables) > 2 and stress == 2:
            mark = "ˌ"
        body = "".join(
            _vowel_ipa(p) if _base(p) in VOWELS else PHONES.get(_base(p), _base(p).lower())
            for p in syl
        )
        out.append(mark + body)
    return "".join(out)


class CMUDict:
    def __init__(self, path: str | Path) -> None:
        self.words: dict[str, list[str]] = {}
        for raw in Path(path).read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            word = parts[0].split("(", 1)[0].lower()
            if word and word not in self.words:
                self.words[word] = parts[1:]

    def word(self, word: str) -> str | None:
        key = re.sub(r"[^a-z']", "", word.lower().replace("’", "'"))
        if not key:
            return None
        if key.endswith("'s") and key not in self.words:
            key = key[:-2]
        phones = self.words.get(key)
        if phones is None:
            return None
        return f"/{phones_to_ipa(phones)}/"

    def phrase(self, text: str) -> tuple[str, list[str]]:
        # Keep apostrophes inside words, split everything else as punctuation.
        cleaned = text.replace("’", "'").replace("“", '"').replace("”", '"')
        cleaned = re.sub(r"[^A-Za-z' \-]", " ", cleaned)
        parts = [p for p in re.split(r"\s+", cleaned.strip()) if p]
        rendered: list[str] = []
        missing: list[str] = []
        weak = {
            "a": "ə", "an": "ən", "the": "ðə", "to": "tə", "of": "əv",
            "and": "ənd", "or": "ɚ", "for": "fɚ", "from": "frəm",
            "as": "əz", "at": "ət", "than": "ðən", "can": "kən",
        }
        for index, part in enumerate(parts):
            if "-" in part:
                sub = [self.word(x) for x in part.split("-") if x]
                if all(sub):
                    rendered.append("-".join(x.strip("/") for x in sub if x))
                else:
                    missing.append(part)
                    rendered.append(part)
                continue
            key = part.lower().replace("'", "")
            if key in weak:
                value = weak[key]
                if key == "the" and index + 1 < len(parts):
                    nxt = parts[index + 1].lower()
                    if nxt[:1] in "aeiou":
                        value = "ði"
                rendered.append(value)
                continue
            ipa = self.word(part)
            if ipa:
                rendered.append(ipa.strip("/"))
            else:
                missing.append(part)
                rendered.append(part)
        return "/" + " ".join(rendered) + "/", missing


def main() -> None:
    if len(sys.argv) < 2:
        print('usage: python scripts/ipa.py "text" [cmudict path]')
        raise SystemExit(2)
    default = Path(__file__).resolve().parents[1] / "data" / "cmudict.dict"
    path = Path(sys.argv[2]) if len(sys.argv) > 2 else default
    dictionary = CMUDict(path)
    print(dictionary.phrase(sys.argv[1]))


if __name__ == "__main__":
    main()
