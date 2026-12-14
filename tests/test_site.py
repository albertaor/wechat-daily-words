from __future__ import annotations

import json
import os
import re
import sys
import unittest
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build  # noqa: E402
import push  # noqa: E402

os.environ.setdefault("START_DATE", "2026-12-14")


class WordBankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bank = json.loads((ROOT / "data" / "words.json").read_text(encoding="utf-8"))

    def test_bank_shape(self) -> None:
        self.assertGreaterEqual(len(self.bank), 8000)
        families = Counter(row["root_family"] for row in self.bank)
        self.assertGreaterEqual(len(families), 120)
        self.assertTrue(all(count >= 1 for count in families.values()), families)
        self.assertEqual(len({row["word"] for row in self.bank}), len(self.bank))
        self.assertTrue(all(row.get("exam_tags") for row in self.bank))
        self.assertGreaterEqual(sum(1 for row in self.bank if row["content_status"] == "full"), 500)
        self.assertTrue(any("考研" in row.get("exam_tags", []) for row in self.bank))
        self.assertTrue(any("雅思" in row.get("exam_tags", []) for row in self.bank))
        self.assertTrue(any("托福" in row.get("exam_tags", []) for row in self.bank))

    def test_required_fields_and_ipa(self) -> None:
        required = ["word", "ipa", "meaning", "level", "exam_tags", "content_status"]
        for row in self.bank:
            for field in required:
                self.assertTrue(row.get(field), f"{row.get('word')} missing {field}")
            self.assertRegex(row["ipa"], r"^/.+/$")
            if row["content_status"] == "full":
                self.assertTrue(row["root"], row["word"])
                self.assertTrue(row["root_note"], row["word"])
                self.assertTrue(row["phrase"], row["word"])
                self.assertRegex(row["phrase_ipa"], r"^/.+/$")

    def test_daily_selection_has_no_repeated_root(self) -> None:
        start = date(2026, 12, 14)
        for offset in range(36):
            day = start + timedelta(days=offset)
            words, issue = build.select_words(self.bank, day, 30, "mix")
            self.assertEqual(issue, offset + 1)
            self.assertEqual(len(words), 30)
            self.assertEqual(len({w["word"] for w in words}), 30)
            self.assertEqual(len({w["root_family"] for w in words}), 30, day)


class PageTests(unittest.TestCase):
    def test_render_page(self) -> None:
        bank = build.load_bank()
        day = date(2026, 12, 14)
        words, issue = build.select_words(bank, day, 30, "mix")
        reviews = build.select_review_words(bank, day, 30, "mix")
        page = build.render_page(words, reviews, day, issue, "https://example.com/words/", "mix", False)
        self.assertEqual(page.count('<article class="card"'), 30)
        self.assertEqual(len(re.findall(r'<button class="speak[^"]*"[^>]*data-kind="word"', page)), 30)
        self.assertEqual(len(re.findall(r'<button class="speak[^"]*"[^>]*data-kind="phrase"', page)), 30)
        self.assertNotIn("lan=uk", page)
        self.assertNotIn("en-GB", page)
        self.assertEqual(page.count('class="word-ipa"'), 30)
        self.assertEqual(page.count('class="phrase-ipa"'), 30)
        self.assertNotIn("__", page)
        self.assertIn("2026-12-14", page)
        self.assertIn("https://example.com/words/", page)
        for word in words:
            self.assertIn(f'data-word="{word["word"]}"', page)

    def test_review_page(self) -> None:
        bank = build.load_bank()
        day = date(2026, 12, 21)
        words, issue = build.select_words(bank, day, 30, "mix")
        reviews = build.select_review_words(bank, day, 30, "mix")
        self.assertEqual(len(reviews), 20)
        page = build.render_page(words, reviews, day, issue, "https://example.com/words/", "mix", False)
        self.assertEqual(page.count('class="review-card"'), 20)
        self.assertIn("艾宾浩斯复习", page)
        self.assertEqual(len(re.findall(r'<button class="speak[^"]*"[^>]*data-kind="word"', page)), 50)

    def test_archive_link_relative(self) -> None:
        bank = build.load_bank()
        day = date(2026, 12, 14)
        words, issue = build.select_words(bank, day, 30, "mix")
        reviews = build.select_review_words(bank, day, 30, "mix")
        page = build.render_page(words, reviews, day, issue, "https://example.com/words/", "mix", True)
        self.assertIn('href="../archive/"', page)
        self.assertIn('href="../"', page)
        self.assertIn("https://example.com/words/archive/2026-12-14.html", page)


class PushTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.payload = json.loads((ROOT / "data" / "today.json").read_text(encoding="utf-8"))

    def test_message_shape(self) -> None:
        message = push.make_messages(self.payload, "https://example.com/words/")
        self.assertEqual(message["title"], f"{self.payload['date_cn']} · 晨间三十词")
        self.assertEqual(message["page_url"], f"https://example.com/words/archive/{self.payload['date']}.html")
        self.assertEqual(message["html"].count("<tr>"), 30)
        for i, word in enumerate(self.payload["words"], 1):
            self.assertIn(f"{i}. **{word['word']}**", message["markdown"])
        self.assertIn("开始今日学习", message["html"])
        self.assertLess(message["markdown"].index("开始今日学习"), message["markdown"].index("1. **"))
        self.assertIn("每天 08:00", message["text"])
        if self.payload.get("reviews"):
            self.assertIn("今日复习", message["markdown"])
        self.assertLess(len(message["markdown"].encode("utf-8")), 30000)
        self.assertLess(len(message["html"].encode("utf-8")), 50000)

    def test_workflow_cron(self) -> None:
        workflow = (ROOT / ".github" / "workflows" / "daily.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "0 0 * * *"', workflow)
        self.assertIn("deploy-pages", workflow)
        self.assertIn("scripts/push.py", workflow)
        self.assertIn("SERVERCHAN_SENDKEY", workflow)
        config = (ROOT / "config.example.json").read_text(encoding="utf-8")
        self.assertIn('"push_channel": "serverchan"', config)
        self.assertIn("serverchan_sendkey", config)

    def test_serverchan_urls(self) -> None:
        self.assertEqual(
            push.serverchan_url("SCT123456"),
            "https://sctapi.ftqq.com/SCT123456.send",
        )
        self.assertEqual(
            push.serverchan_url("sctp123tABC"),
            "https://123.push.ft07.com/send/sctp123tABC.send",
        )

    def test_exam_modes(self) -> None:
        bank = build.load_bank()
        for mode, label in (("kaoyan", "考研"), ("ielts", "雅思"), ("toefl", "托福")):
            picked = build.filter_by_exam(bank, mode)
            self.assertTrue(picked)
            self.assertTrue(all(label in row.get("exam_tags", []) for row in picked))
            words, _ = build.select_words(bank, date(2026, 12, 21), 30, mode)
            self.assertEqual(len(words), 30)


if __name__ == "__main__":
    unittest.main()
