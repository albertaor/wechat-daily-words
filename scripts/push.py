#!/usr/bin/env python3
"""Push today's words to personal WeChat via Server酱.

  console     write a local preview into outbox/ (no network)
  serverchan  https://sct.ftqq.com

Configuration is read from config.json (optional) and environment variables.
Environment variables always win.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
ARCHIVE_DATA = DATA / "archive"
OUTBOX = ROOT / "outbox"
CONFIG_PATH = ROOT / "config.json"


def load_config() -> dict:
    cfg: dict = {}
    if CONFIG_PATH.exists():
        try:
            cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception as exc:
            raise SystemExit(f"config.json 解析失败：{exc}")
    mapping = {
        "site_url": "SITE_URL",
        "push_channel": "PUSH_CHANNEL",
        "serverchan_sendkey": "SERVERCHAN_SENDKEY",
    }
    for key, env in mapping.items():
        if os.environ.get(env) is not None:
            cfg[key] = os.environ[env]
    return cfg


def payload_for(date: str | None) -> dict:
    if date:
        path = ARCHIVE_DATA / f"{date}.json"
    else:
        path = DATA / "today.json"
    if not path.exists():
        raise SystemExit(f"找不到当日数据：{path}\n请先运行 python scripts/build.py")
    return json.loads(path.read_text(encoding="utf-8"))


def normalize_url(url: str) -> str:
    url = (url or "").strip() or "http://localhost:8000/"
    return url if url.endswith("/") else url + "/"


def make_messages(payload: dict, site_url: str) -> dict:
    date = payload["date"]
    words = payload.get("words", [])
    date_cn = payload.get("date_cn") or date
    weekday = payload.get("weekday", "")
    issue = int(payload.get("issue", 1))
    exam_label = payload.get("exam_label", "")
    reviews = payload.get("reviews", [])
    review_count = int(payload.get("review_count", len(reviews)))
    page_url = f"{site_url}archive/{date}.html"
    title = f"{date_cn} · 晨间三十词"

    rows = []
    md_rows = []
    for i, w in enumerate(words, 1):
        word = html.escape(str(w.get("word", "")))
        ipa = html.escape(str(w.get("ipa", "")))
        pos = html.escape(str(w.get("pos", "")))
        meaning = html.escape(str(w.get("meaning", "")))
        root = html.escape(str(w.get("root", "")))
        phrase = html.escape(str(w.get("phrase", "")))
        phrase_ipa = html.escape(str(w.get("phrase_ipa", "")))
        root_line = f'<span style="font-size:11px;color:#a98545;">词根：{root}</span><br>' if root else ""
        phrase_line = (
            f'<span style="font-size:11px;color:#7b8d82;line-height:1.5;">例句：{phrase}</span><br>'
            if phrase
            else ""
        )
        phrase_ipa_line = (
            f'<span style="font-family:Menlo,Consolas,monospace;font-size:10px;color:#8fa096;">{phrase_ipa}</span>'
            if phrase_ipa
            else ""
        )
        rows.append(
            f'<tr><td style="padding:9px 0;border-bottom:1px solid #eee7da;color:#a98545;'
            f'font-size:11px;width:26px;vertical-align:top;">{i:02d}</td>'
            f'<td style="padding:9px 0;border-bottom:1px solid #eee7da;vertical-align:top;">'
            f'<span style="font-family:Georgia,\'Times New Roman\',serif;font-size:17px;font-weight:600;'
            f'color:#173d33;">{word}</span> '
            f'<span style="font-family:Menlo,Consolas,monospace;font-size:11px;color:#7b8d82;">{ipa}</span><br>'
            f'<span style="font-size:12px;color:#596b60;">{pos} {meaning}</span><br>'
            f'{root_line}{phrase_line}{phrase_ipa_line}</td></tr>'
        )
        md = f"{i}. **{word}** `{ipa}` {pos} {meaning}"
        if root:
            md += f"  \n   词根：{root}"
        if phrase:
            md += f"  \n   例句：{phrase}"
        if phrase_ipa:
            md += f"  \n   `{phrase_ipa}`"
        md_rows.append(md)

    review_head = f" · {review_count} 个复习词" if review_count else ""
    review_words = " · ".join(str(w.get("word", "")) for w in reviews[:12])
    review_ellipsis = " …" if review_count > 12 else ""
    review_html = ""
    review_md = ""
    review_text = ""
    if review_count:
        review_html = f"""
  <div style="font-size:12px;color:#7b8d82;margin:0 0 6px;">艾宾浩斯复习：<b style="color:#173d33;">{review_count}</b> 个到期词</div>
  <div style="font-size:11px;color:#8fa096;line-height:1.7;margin-bottom:16px;">{html.escape(review_words)}{review_ellipsis}</div>"""
        review_md = f"\n\n### 今日复习（{review_count}）\n\n{review_words}{review_ellipsis}"
        review_text = f"\n\n今日复习：{review_count} 个到期词\n{review_words}{review_ellipsis}"

    button_style = (
        "display:block;text-align:center;background:#1f5d4a;color:#fffdf8;"
        "text-decoration:none;padding:13px 18px;border-radius:999px;font-size:14px;"
        "font-weight:600;letter-spacing:.5px;"
    )
    html_body = f"""<div style="max-width:560px;margin:0 auto;padding:4px 2px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif;color:#173d33;line-height:1.65;">
  <div style="font-size:10px;letter-spacing:2px;color:#c98a2e;font-weight:700;">MORNING WORDS · DAY {issue:03d}</div>
  <div style="font-family:Georgia,'Times New Roman',serif;font-size:27px;line-height:1.2;margin:7px 0 2px;color:#173d33;">晨间三十词<span style="color:#df6b4f;">。</span></div>
  <div style="font-size:12px;color:#7b8d82;margin-bottom:14px;">{date_cn} · {weekday} · {exam_label} · {len(words)} 个新词{review_head}</div>
  <a href="{html.escape(page_url)}" style="{button_style}margin-bottom:14px;">▶ 开始今日学习 →</a>
  <div style="font-size:13px;color:#4e6257;margin-bottom:6px;">今天把单词拆开看。点开页面，点小喇叭听单词和例句的美式发音。</div>
  <table style="width:100%;border-collapse:collapse;margin:4px 0 16px;">{''.join(rows)}</table>
{review_html}
  <a href="{html.escape(page_url)}" style="{button_style}">再次打开今日词单 →</a>
  <div style="text-align:center;font-size:11px;color:#93a198;margin-top:12px;">每天 08:00 自动推送 · 词根记忆法</div>
</div>"""

    markdown = (
        f"### {date_cn} · 晨间三十词\n\n"
        f"> {weekday} · {exam_label} · {len(words)} 个新词{review_head}\n\n"
        f"[**▶ 开始今日学习 →**]({page_url})\n\n"
        + "\n".join(md_rows)
        + review_md
        + f"\n\n[再次打开今日词单 →]({page_url})\n\n"
        "每天 08:00 自动推送 · 词根记忆法"
    )

    text = (
        f"{date_cn} · 晨间三十词\n{weekday} · {exam_label} · {len(words)} 个新词{review_head}\n\n"
        f"开始学习：{page_url}\n\n"
        + "\n".join(
            f"{i:02d}. {w.get('word')} {w.get('ipa')} {w.get('pos')} {w.get('meaning')}"
            + (f"\n    词根：{w.get('root')}" if w.get("root") else "")
            + (f"\n    例句：{w.get('phrase')}" if w.get("phrase") else "")
            + (f"\n    音标：{w.get('phrase_ipa')}" if w.get("phrase_ipa") else "")
            for i, w in enumerate(words, 1)
        )
        + review_text
        + f"\n\n开始学习：{page_url}\n每天 08:00 自动推送"
    )
    return {
        "title": title,
        "html": html_body,
        "markdown": markdown,
        "text": text,
        "page_url": page_url,
        "date": date,
        "issue": issue,
    }


def post_json(url: str, data: dict, headers: dict | None = None) -> dict:
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    hdrs = {"Content-Type": "application/json; charset=utf-8", "User-Agent": "morning-words/1.0"}
    if headers:
        hdrs.update(headers)
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, data=body, headers=hdrs, method="POST")
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode("utf-8", "replace")
            return json.loads(raw)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:400]
            last_error = RuntimeError(f"HTTP {exc.code}: {detail}")
            if 400 <= exc.code < 500:
                break
        except Exception as exc:
            last_error = exc
        time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"请求失败：{last_error}")


def serverchan_url(sendkey: str) -> str:
    if sendkey.startswith("sctp"):
        match = re.match(r"sctp(\d+)t", sendkey)
        if not match:
            raise SystemExit("Server酱³ SendKey 格式不正确。")
        return f"https://{match.group(1)}.push.ft07.com/send/{sendkey}.send"
    return f"https://sctapi.ftqq.com/{sendkey}.send"


def send_serverchan(cfg: dict, message: dict) -> None:
    sendkey = str(cfg.get("serverchan_sendkey", "")).strip()
    if not sendkey:
        raise SystemExit("缺少 SERVERCHAN_SENDKEY。")
    result = post_json(
        serverchan_url(sendkey),
        {"title": message["title"], "desp": message["markdown"]},
    )
    if result.get("code") != 0:
        raise RuntimeError(f"Server酱返回异常：{result}")
    print(f"Server酱已发送：{result.get('message', 'ok')}")


def write_console(message: dict) -> None:
    OUTBOX.mkdir(exist_ok=True)
    (OUTBOX / f"{message['date']}.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>"
        + html.escape(message["title"])
        + "</title><body style='background:#f4efe6;padding:24px;'>"
        + message["html"]
        + "</body>",
        encoding="utf-8",
    )
    (OUTBOX / f"{message['date']}.md").write_text(message["markdown"], encoding="utf-8")
    print("console 模式：预览已写入 outbox/")
    print(f"  页面：{message['page_url']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Push the daily words to WeChat.")
    parser.add_argument("--date", help="YYYY-MM-DD, default data/today.json")
    parser.add_argument("--channel", help="console / serverchan")
    parser.add_argument("--dry-run", action="store_true", help="force console output")
    args = parser.parse_args()

    cfg = load_config()
    payload = payload_for(args.date)
    site_url = normalize_url(str(cfg.get("site_url") or payload.get("site_url") or ""))
    message = make_messages(payload, site_url)

    channel = "console" if args.dry_run else str(args.channel or cfg.get("push_channel") or "console").lower()
    if channel == "console":
        write_console(message)
        return
    if channel == "serverchan":
        send_serverchan(cfg, message)
    else:
        raise SystemExit(f"未知推送渠道：{channel}")
    print(f"完成：{message['page_url']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"推送失败：{exc}", file=sys.stderr)
        raise SystemExit(1)
