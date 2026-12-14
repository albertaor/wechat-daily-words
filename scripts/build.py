#!/usr/bin/env python3
"""Build the daily mobile page and archive data.

Examples:
    python scripts/build.py
    python scripts/build.py --date 2026-12-14
    python scripts/build.py --count 10 --site-url https://name.github.io/words/
"""
from __future__ import annotations

import argparse
import html
import json
import os
import random
import re
import shutil
import sys
from collections import OrderedDict
from datetime import date as Date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "scripts" / "template.html"
DATA = ROOT / "data"
PUBLIC = ROOT / "public"
ARCHIVE = PUBLIC / "archive"
PUBLIC_DATA = PUBLIC / "data"
ARCHIVE_DATA = DATA / "archive"
SETTINGS = DATA / "settings.json"
CN_TZ = timezone(timedelta(hours=8))
WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
MONTHS_EN = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def today_cn() -> Date:
    return datetime.now(CN_TZ).date()


def load_config_file() -> dict:
    cfg_path = ROOT / "config.json"
    if not cfg_path.exists():
        return {}
    try:
        return json.loads(cfg_path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def load_settings() -> dict:
    if not SETTINGS.exists():
        return {}
    try:
        return json.loads(SETTINGS.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_settings(settings: dict) -> None:
    SETTINGS.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")


def get_start_date() -> Date:
    env = os.environ.get("START_DATE")
    if env:
        return Date.fromisoformat(env)
    settings = load_settings()
    value = str(settings.get("start_date") or "2026-12-13")
    return Date.fromisoformat(value)


def configured_site_url() -> str:
    env = os.environ.get("SITE_URL")
    if env:
        return env
    cfg = load_config_file()
    if cfg.get("site_url"):
        return str(cfg["site_url"])
    return "http://localhost:8000/"


def parse_date(value: str | None) -> Date:
    if not value:
        return today_cn()
    return Date.fromisoformat(value)


def load_bank() -> list[dict]:
    path = DATA / "words.json"
    if not path.exists():
        raise SystemExit(f"找不到词库：{path}\n请先运行 scripts/build_bank.py 生成 data/words.json。")
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        raw = raw.get("words", [])
    if not isinstance(raw, list):
        raise SystemExit("data/words.json 必须是数组，或包含 words 数组的对象。")

    seen: set[str] = set()
    words: list[dict] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        word = str(item.get("word", "")).strip().lower()
        if not word or word in seen:
            continue
        seen.add(word)
        words.append(normalize_entry(item))
    if not words:
        raise SystemExit("词库为空。")
    return words


def _ipa(value: str) -> str:
    value = str(value or "").strip()
    value = value.replace("[", "/").replace("]", "/").replace("／", "/")
    if not value:
        return ""
    if not value.startswith("/"):
        value = "/" + value
    if not value.endswith("/"):
        value = value + "/"
    return value


def normalize_entry(item: dict) -> dict:
    word = str(item.get("word", "")).strip().lower()
    root = str(item.get("root", "")).strip()
    parts = item.get("root_parts") or []
    clean_parts: list[dict[str, str]] = []
    if isinstance(parts, list):
        for part in parts[:4]:
            if isinstance(part, dict):
                p = str(part.get("part", "")).strip()
                m = str(part.get("meaning", "")).strip()
                if p or m:
                    clean_parts.append({"part": p, "meaning": m})
            elif isinstance(part, str) and part.strip():
                clean_parts.append({"part": part.strip(), "meaning": ""})
    if not clean_parts:
        # Best-effort fallback for hand-written entries.
        bits = [b.strip() for b in re.split(r"[；;]", root) if b.strip()]
        for bit in bits[:3]:
            if "=" in bit:
                p, m = bit.split("=", 1)
                clean_parts.append({"part": p.strip(), "meaning": m.strip()})
    phrase = str(item.get("phrase", "")).strip()
    phrase_ipa = _ipa(item.get("phrase_ipa", ""))
    ipa = _ipa(item.get("ipa", ""))
    level = str(item.get("level", "CET4")).strip() or "CET4"
    if level not in {"CET4", "CET6", "考研", "雅思", "托福"}:
        level = "CET4"
    exam_tags = item.get("exam_tags")
    if isinstance(exam_tags, str):
        exam_tags = [exam_tags]
    if not isinstance(exam_tags, list):
        exam_tags = []
    exam_tags = [str(x).strip() for x in exam_tags if str(x).strip()]
    exam = str(item.get("exam", "")).strip()
    if exam in {"考研", "雅思", "托福"} and exam not in exam_tags:
        exam_tags.append(exam)
    if not exam_tags:
        if level == "考研":
            exam_tags = ["考研"]
        elif level == "雅思":
            exam_tags = ["雅思", "托福"]
        elif level in {"CET6", "托福"}:
            exam_tags = ["考研", "雅思", "托福"]
    content_status = str(item.get("content_status", "")).strip()
    if content_status not in {"full", "partial", "basic"}:
        if root and phrase:
            content_status = "full"
        elif phrase:
            content_status = "partial"
        else:
            content_status = "basic"
    return {
        "word": word,
        "ipa": ipa or "/—/",
        "pos": str(item.get("pos", "")).strip() or "n.",
        "meaning": str(item.get("meaning", "")).strip() or "—",
        "root": root,
        "root_parts": clean_parts,
        "root_note": str(item.get("root_note", "")).strip(),
        "phrase": phrase,
        "phrase_ipa": phrase_ipa,
        "phrase_cn": str(item.get("phrase_cn", "")).strip(),
        "level": level,
        "root_family": str(item.get("root_family", "")).strip() or "base:" + word,
        "exam_tags": exam_tags,
        "content_status": content_status,
    }


def _root_key(word: dict) -> str:
    return (word.get("root_family") or re.split(r"[；;]", word["root"])[0]).strip().lower()


def make_deck(words: list[dict]) -> list[dict]:
    """Round-robin across root families so a day never repeats one root."""
    groups: "OrderedDict[str, list[dict]]" = OrderedDict()
    for word in words:
        groups.setdefault(_root_key(word), []).append(word)
    roots = list(groups)
    random.Random(20260101).shuffle(roots)
    deck: list[dict] = []
    for layer in range(max(len(v) for v in groups.values())):
        for root in roots:
            if layer < len(groups[root]):
                deck.append(groups[root][layer])
    return deck


def filter_by_exam(words: list[dict], exam_mode: str) -> list[dict]:
    mode = (exam_mode or "mix").strip().lower()
    labels = {
        "kaoyan": "考研",
        "ielts": "雅思",
        "toefl": "托福",
    }
    if mode in labels:
        picked = [w for w in words if labels[mode] in w.get("exam_tags", [])]
    else:
        picked = [w for w in words if w.get("exam_tags")]
    return picked or [w for w in words if w.get("exam_tags")] or words


def select_words(
    words: list[dict],
    day: Date,
    count: int,
    exam_mode: str = "mix",
) -> tuple[list[dict], int]:
    start = get_start_date()
    day_index = max(0, (day - start).days)
    deck = make_deck(filter_by_exam(words, exam_mode))
    priority = {"full": 0, "partial": 1, "basic": 2}
    deck.sort(key=lambda w: priority.get(w.get("content_status", "basic"), 9))
    offset = (day_index * count) % len(deck)
    picked: list[dict] = []
    used: set[str] = set()
    cursor = offset
    scanned = 0
    while len(picked) < count and scanned < len(deck):
        word = deck[cursor % len(deck)]
        cursor += 1
        scanned += 1
        key = _root_key(word)
        if key in used:
            continue
        used.add(key)
        picked.append(word)
    if len(picked) < count:
        for i in range(count - len(picked)):
            picked.append(deck[(offset + i) % len(deck)])
    return picked, day_index + 1


def parse_intervals(raw: str | None = None) -> list[int]:
    value = raw or os.environ.get("REVIEW_INTERVALS", "1,2,4,7,15")
    intervals: list[int] = []
    for bit in value.split(","):
        try:
            days = int(bit.strip())
        except ValueError:
            continue
        if days > 0 and days not in intervals:
            intervals.append(days)
    return sorted(intervals, reverse=True)


def select_review_words(
    words: list[dict],
    day: Date,
    count: int,
    exam_mode: str = "mix",
    intervals: list[int] | None = None,
) -> list[dict]:
    """Return words introduced on D-1/D-2/D-4/D-7/D-15, oldest first."""
    start = get_start_date()
    current, _ = select_words(words, day, count, exam_mode)
    current_words = {w["word"] for w in current}
    reviews: list[dict] = []
    seen: set[str] = set()
    for interval in intervals or parse_intervals():
        prior_day = day - timedelta(days=interval)
        if prior_day < start:
            continue
        prior, _ = select_words(words, prior_day, count, exam_mode)
        for word in prior:
            key = word["word"]
            if key in current_words or key in seen:
                continue
            seen.add(key)
            item = dict(word)
            item["review_interval"] = interval
            reviews.append(item)
    limit = int(os.environ.get("REVIEW_LIMIT", "20"))
    if limit > 0:
        reviews = reviews[:limit]
    return reviews


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def render_cards(words: list[dict]) -> str:
    cards: list[str] = []
    for i, word in enumerate(words):
        parts = "".join(
            f'<span class="part"><b>{esc(p["part"])}</b><i>{esc(p["meaning"])}</i></span>'
            for p in word["root_parts"]
        )
        level_class = {
            "CET4": "level-cet4",
            "CET6": "level-cet6",
            "考研": "level-kaoyan",
            "雅思": "level-ielts",
            "托福": "level-toefl",
        }.get(word["level"], "level-cet4")
        speaker_svg = (
            '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
            '<path class="spk" d="M4 9.2v5.6h3.8l5.1 4.1V5.1L7.8 9.2H4z"/>'
            '<path class="wave w1" d="M15.6 9.1a4.1 4.1 0 0 1 0 5.8"/>'
            '<path class="wave w2" d="M18.1 6.6a7.6 7.6 0 0 1 0 10.8"/>'
            "</svg>"
        )

        def speak_button(kind: str, text: str, small: bool = False) -> str:
            classes = "speak speak-small" if small else "speak"
            return (
                f'<button class="{classes}" type="button" data-kind="{kind}" '
                f'data-index="{i}" data-text="{esc(text)}" aria-label="播放 {esc(text)} 的美式发音">'
                f'{speaker_svg}<span class="speak-accent">美</span></button>'
            )

        word_buttons = (
            '<div class="pronounce" role="group" aria-label="' + esc(word["word"]) + ' 发音">'
            + speak_button("word", word["word"])
            + "</div>"
        )
        has_root = bool(word["root"] or word["root_parts"] or word["root_note"])
        has_phrase = bool(word["phrase"])
        phrase_buttons = ""
        if has_phrase:
            phrase_buttons = (
                '<div class="pronounce pronounce-small" role="group" aria-label="例句发音">'
                + speak_button("phrase", word["phrase"], small=True)
                + "</div>"
            )
        root_html = ""
        if has_root:
            root_html = f"""
        <div class="root-box">
          <div class="root-head">
            <span class="root-kicker">词根拆解</span>
            <span class="root-tag">{esc(word['root'])}</span>
          </div>
          <div class="parts">{parts}</div>
          <p class="root-note"><span class="arrow">→</span>{esc(word['root_note'])}</p>
        </div>"""
        phrase_html = ""
        if has_phrase:
            phrase_ipa = (
                f'<p class="phrase-ipa" lang="en">{esc(word["phrase_ipa"])}</p>'
                if word["phrase_ipa"]
                else ""
            )
            phrase_cn = (
                f'<p class="phrase-cn">{esc(word["phrase_cn"])}</p>'
                if word["phrase_cn"]
                else ""
            )
            phrase_html = f"""
        <div class="phrase">
          <div class="phrase-head">
            <span class="phrase-kicker">例句 <em>PHRASE</em></span>
            {phrase_buttons}
          </div>
          <p class="phrase-en" lang="en">{esc(word['phrase'])}</p>
          {phrase_ipa}
          {phrase_cn}
        </div>"""
        pending = ""
        if not has_root or not has_phrase:
            missing = []
            if not has_root:
                missing.append("词根")
            if not has_phrase:
                missing.append("例句")
            pending = (
                '<p class="content-pending">'
                + " / ".join(missing)
                + "待补 · 先记发音和释义</p>"
            )
        cards.append(
            f"""
      <article class="card" style="--i:{i}" data-index="{i}" data-word="{esc(word['word'])}" data-phrase="{esc(word['phrase'])}" data-status="{word['content_status']}">
        <div class="card-top">
          <span class="card-index">{i + 1:02d}</span>
          <span class="level {level_class}">{esc(word['level'])}</span>
          <button class="learn" type="button" data-index="{i}" aria-pressed="false" aria-label="标记 {esc(word['word'])} 为已掌握">
            <span class="check-mark">✓</span>
          </button>
        </div>
        <div class="word-line">
          <h2 class="word" lang="en">{esc(word['word'])}</h2>
          {word_buttons}
        </div>
        <p class="word-ipa" lang="en">{esc(word['ipa'])}</p>
        <p class="meaning"><span class="pos">{esc(word['pos'])}</span>{esc(word['meaning'])}</p>
        {pending}
        {root_html}
        {phrase_html}
      </article>"""
        )
    return "".join(cards)


def render_reviews(reviews: list[dict]) -> str:
    if not reviews:
        return ""
    cards: list[str] = []
    speaker_svg = (
        '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
        '<path class="spk" d="M4 9.2v5.6h3.8l5.1 4.1V5.1L7.8 9.2H4z"/>'
        '<path class="wave w1" d="M15.6 9.1a4.1 4.1 0 0 1 0 5.8"/>'
        '<path class="wave w2" d="M18.1 6.6a7.6 7.6 0 0 1 0 10.8"/>'
        "</svg>"
    )
    for i, word in enumerate(reviews):
        root_line = f'<p class="review-root">{esc(word["root"])}</p>' if word["root"] else ""
        detail_parts = []
        if word["root_note"]:
            detail_parts.append(f'<p>{esc(word["root_note"])}</p>')
        if word["phrase"]:
            detail_parts.append(f'<p class="review-phrase" lang="en">{esc(word["phrase"])}</p>')
        if word["phrase_cn"]:
            detail_parts.append(f'<p class="review-cn">{esc(word["phrase_cn"])}</p>')
        detail = ""
        if detail_parts:
            detail = (
                '<details class="review-detail"><summary>看词根 / 例句</summary>'
                + "".join(detail_parts)
                + "</details>"
            )
        cards.append(
            f"""
      <article class="review-card" data-index="{i}" data-word="{esc(word['word'])}">
        <div class="review-top">
          <span class="review-index">{i + 1:02d}</span>
          <span class="review-interval">D+{word['review_interval']}</span>
        </div>
        <div class="review-word-line">
          <h3 class="review-word" lang="en">{esc(word['word'])}</h3>
          <button class="speak speak-small" type="button" data-kind="word" data-text="{esc(word['word'])}" aria-label="播放 {esc(word['word'])} 的美式发音">
            {speaker_svg}<span class="speak-accent">美</span>
          </button>
        </div>
        <p class="review-ipa" lang="en">{esc(word['ipa'])}</p>
        <p class="review-meaning"><span class="pos">{esc(word['pos'])}</span>{esc(word['meaning'])}</p>
        {root_line}
        {detail}
      </article>"""
        )
    return f"""
  <section class="review-section">
    <div class="review-heading">
      <div>
        <p class="review-kicker">EBBINGHAUS REVIEW</p>
        <h2>艾宾浩斯复习<span class="title-dot">。</span></h2>
      </div>
      <p class="review-summary">{len(reviews)} 个到期词 · 1/2/4/7/15 天</p>
    </div>
    <div class="review-grid">{''.join(cards)}</div>
  </section>"""


def render_archive_index() -> None:
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    items: list[str] = []
    for path in sorted(ARCHIVE.glob("20??-??-??.html"), reverse=True):
        iso = path.stem
        data_path = ARCHIVE_DATA / f"{iso}.json"
        preview = ""
        if data_path.exists():
            try:
                payload = json.loads(data_path.read_text(encoding="utf-8"))
                preview = " · ".join(w["word"] for w in payload.get("words", [])[:4])
            except Exception:
                preview = ""
        try:
            d = Date.fromisoformat(iso)
            label = f"{d.month}月{d.day}日 · {WEEKDAYS[d.weekday()]}"
        except ValueError:
            label = iso
        items.append(
            f'<li><a href="./{iso}.html"><span class="d">{label}</span>'
            f'<span class="p">{esc(preview)}</span></a></li>'
        )
    body = "\n".join(items) or '<li class="empty">还没有往期词单。</li>'
    page = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#f4efe6">
<title>往期词单 · 晨间三十词</title>
<style>
  :root{{--paper:#f4efe6;--card:#fffdf8;--ink:#173d33;--muted:#6f7f74;--line:#e7ddcf;--green:#1f5d4a;--amber:#c98a2e;--serif:"Iowan Old Style","Palatino Linotype","Book Antiqua",Georgia,serif;--sans:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}}
  *{{box-sizing:border-box}} body{{margin:0;background:radial-gradient(1000px 500px at 100% 0,#f9e7cf 0,transparent 55%),var(--paper);color:var(--ink);font-family:var(--sans);-webkit-font-smoothing:antialiased}}
  .wrap{{width:min(720px,100%);margin:0 auto;padding:28px 20px calc(40px + env(safe-area-inset-bottom))}}
  .brand{{font-size:10px;letter-spacing:.2em;color:var(--green);text-decoration:none;font-weight:700}}
  h1{{font-family:var(--serif);font-size:clamp(34px,8vw,46px);font-weight:500;margin:28px 0 8px;letter-spacing:-.02em}}
  .sub{{color:var(--muted);font-size:14px;margin:0 0 26px}}
  ul{{list-style:none;margin:0;padding:0;display:grid;gap:10px}}
  li a{{display:flex;justify-content:space-between;gap:18px;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;box-shadow:0 1px 0 rgba(23,61,51,.03)}}
  li a:active{{transform:translateY(1px)}}
  .d{{font-weight:600;font-size:14px;white-space:nowrap}}
  .p{{font-family:var(--serif);color:var(--muted);font-size:13px;text-align:right;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
  .empty{{color:var(--muted);padding:20px}} .back{{display:inline-block;margin-top:24px;color:var(--green);text-decoration:none;font-size:13px}}
</style>
</head>
<body><div class="wrap">
  <a class="brand" href="../">MORNING WORDS</a>
  <h1>往期词单<span style="color:#df6b4f">。</span></h1>
  <p class="sub">每天 10 个词，慢慢攒成自己的词根地图。</p>
  <ul>{body}</ul>
  <a class="back" href="../">← 回到今天</a>
</div></body></html>"""
    (ARCHIVE / "index.html").write_text(page, encoding="utf-8")


def exam_label(mode: str) -> str:
    return {
        "kaoyan": "考研",
        "ielts": "雅思",
        "toefl": "托福",
        "mix": "考研 / 雅思 / 托福",
    }.get((mode or "mix").lower(), "考研 / 雅思 / 托福")


def render_page(
    words: list[dict],
    reviews: list[dict],
    day: Date,
    issue: int,
    site_url: str,
    exam_mode: str,
    archive_page: bool,
) -> str:
    template = TEMPLATE.read_text(encoding="utf-8")
    date_cn = f"{day.year}年{day.month}月{day.day}日"
    date_short = f"{day.year}.{day.month:02d}.{day.day:02d}"
    date_week = f"{day.month}月{day.day}日 · {WEEKDAYS[day.weekday()]}"
    date_en = f"{MONTHS_EN[day.month - 1]} {day.day:02d} · {WEEKDAYS[day.weekday()]}"
    root_count = len({_root_key(w) for w in words})
    title = f"晨间三十词 · {day.month}月{day.day}日"
    desc = f"{date_week}，{len(words)} 个新词 + {len(reviews)} 个艾宾浩斯复习词。拆开记，记得住。"
    home = "../" if archive_page else "./"
    archive_href = "../archive/" if archive_page else "archive/"
    canonical = f"{site_url}archive/{day.isoformat()}.html" if archive_page else site_url
    page = (
        template.replace("__PAGE_TITLE__", esc(title))
        .replace("__DESCRIPTION__", esc(desc))
        .replace("__CANONICAL__", esc(canonical))
        .replace("__DATE_CN__", esc(date_cn))
        .replace("__DATE_SHORT__", esc(date_short))
        .replace("__DATE_WEEK__", esc(date_week))
        .replace("__DATE_EN__", esc(date_en))
        .replace("__DATE_ISO__", day.isoformat())
        .replace("__ISSUE__", f"{issue:03d}")
        .replace("__COUNT__", str(len(words)))
        .replace("__ROOT_COUNT__", str(root_count))
        .replace("__REVIEW_COUNT__", str(len(reviews)))
        .replace("__EXAM_LABEL__", esc(exam_label(exam_mode)))
        .replace("__CARDS__", render_cards(words))
        .replace("__REVIEW_SECTION__", render_reviews(reviews))
        .replace("__HOME__", home)
        .replace("__ARCHIVE__", archive_href)
    )
    return page


def write_outputs(
    words: list[dict],
    reviews: list[dict],
    day: Date,
    issue: int,
    site_url: str,
    exam_mode: str,
) -> None:
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    ARCHIVE_DATA.mkdir(parents=True, exist_ok=True)
    PUBLIC_DATA.mkdir(parents=True, exist_ok=True)
    page = render_page(words, reviews, day, issue, site_url, exam_mode, archive_page=False)
    archive_page = render_page(words, reviews, day, issue, site_url, exam_mode, archive_page=True)
    (PUBLIC / "index.html").write_text(page, encoding="utf-8")
    (ARCHIVE / f"{day.isoformat()}.html").write_text(archive_page, encoding="utf-8")
    payload = {
        "date": day.isoformat(),
        "issue": issue,
        "date_cn": f"{day.month}月{day.day}日",
        "weekday": WEEKDAYS[day.weekday()],
        "site_url": site_url,
        "exam_mode": exam_mode,
        "exam_label": exam_label(exam_mode),
        "review_count": len(reviews),
        "words": words,
        "reviews": reviews,
    }
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    (DATA / "today.json").write_text(text, encoding="utf-8")
    (ARCHIVE_DATA / f"{day.isoformat()}.json").write_text(text, encoding="utf-8")
    (PUBLIC_DATA / f"{day.isoformat()}.json").write_text(text, encoding="utf-8")
    render_archive_index()


def main() -> None:
    settings = load_settings()
    parser = argparse.ArgumentParser(description="Build the daily words page.")
    parser.add_argument("--date", help="YYYY-MM-DD, default today in Asia/Shanghai")
    parser.add_argument(
        "--count",
        type=int,
        default=int(os.environ.get("WORDS_PER_DAY", str(settings.get("words_per_day", 30)))),
    )
    parser.add_argument("--site-url", default=None)
    parser.add_argument("--exam", default=None, choices=["mix", "kaoyan", "ielts", "toefl"])
    parser.add_argument("--review-intervals", default=None)
    args = parser.parse_args()

    day = parse_date(args.date)
    if args.count < 1:
        raise SystemExit("--count 必须大于 0")
    site_url = (args.site_url or configured_site_url()).strip()
    if not site_url.endswith("/"):
        site_url += "/"

    cfg = load_config_file()
    exam_mode = (
        args.exam
        or os.environ.get("EXAM_MODE")
        or str(cfg.get("exam_mode") or settings.get("exam_mode") or "mix")
    )
    review_intervals = (
        args.review_intervals
        or os.environ.get("REVIEW_INTERVALS")
        or str(cfg.get("review_intervals") or settings.get("review_intervals") or "1,2,4,7,15")
    )
    if exam_mode not in {"mix", "kaoyan", "ielts", "toefl"}:
        raise SystemExit("--exam 只能是 mix / kaoyan / ielts / toefl")
    if not review_intervals:
        review_intervals = "1,2,4,7,15"
    os.environ.setdefault("REVIEW_LIMIT", str(settings.get("review_limit", 20)))

    bank = load_bank()
    picked, issue = select_words(bank, day, args.count, exam_mode)
    reviews = select_review_words(bank, day, args.count, exam_mode, parse_intervals(review_intervals))
    write_outputs(picked, reviews, day, issue, site_url, exam_mode)
    print(f"已生成 {day.isoformat()} · 第 {issue:03d} 期 · 新词 {len(picked)} · 复习 {len(reviews)}")
    print(f"页面：{PUBLIC / 'index.html'}")
    print(f"数据：{DATA / 'today.json'}")
    print(f"归档：{ARCHIVE / (day.isoformat() + '.html')}")


if __name__ == "__main__":
    main()
