#!/usr/bin/env python3
"""Pre-generate a full static year for GitHub-free hosting.

This produces:
  public/index.html
  public/archive/YYYY-MM-DD.html
  public/data/YYYY-MM-DD.json
  public/archive/index.html

Cloudflare Pages can host the public/ folder directly (no GitHub), and a
Cloudflare Worker cron can read public/data/<today>.json and call Server酱.
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a full static word-book year.")
    parser.add_argument("--start", default=os.environ.get("START_DATE") or build.get_start_date().isoformat())
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--count", type=int, default=30)
    parser.add_argument("--exam", default=os.environ.get("EXAM_MODE", "mix"), choices=["mix", "kaoyan", "ielts", "toefl"])
    parser.add_argument("--review-intervals", default=os.environ.get("REVIEW_INTERVALS", "1,2,4,7,15"))
    parser.add_argument("--site-url", default=os.environ.get("SITE_URL", "https://morning-words.pages.dev/"))
    args = parser.parse_args()

    start = date.fromisoformat(args.start)
    site_url = args.site_url.strip()
    if not site_url.endswith("/"):
        site_url += "/"
    os.environ["START_DATE"] = start.isoformat()

    settings = build.load_settings()
    settings["start_date"] = start.isoformat()
    settings["exam_mode"] = args.exam
    settings["review_intervals"] = args.review_intervals
    settings["words_per_day"] = args.count
    build.save_settings(settings)

    bank = build.load_bank()
    intervals = build.parse_intervals(args.review_intervals)
    if args.days < 1:
        raise SystemExit("--days 必须大于 0")

    for offset in range(args.days):
        day = start + timedelta(days=offset)
        words, issue = build.select_words(bank, day, args.count, args.exam)
        reviews = build.select_review_words(bank, day, args.count, args.exam, intervals)
        build.write_outputs(words, reviews, day, issue, site_url, args.exam)
        if (offset + 1) % 30 == 0 or offset == args.days - 1:
            print(f"  {offset + 1}/{args.days}  {day.isoformat()}  新词 {len(words)}  复习 {len(reviews)}")

    # Keep the root page on the first day rather than the last generated day.
    words, issue = build.select_words(bank, start, args.count, args.exam)
    reviews = build.select_review_words(bank, start, args.count, args.exam, intervals)
    build.write_outputs(words, reviews, start, issue, site_url, args.exam)

    print(f"完成：{args.days} 天")
    print(f"  首页：{start.isoformat()}")
    print(f"  归档：{ROOT / 'public' / 'archive'}")
    print(f"  每日 JSON：{ROOT / 'public' / 'data'}")
    print(f"  SITE_URL：{site_url}")


if __name__ == "__main__":
    main()
