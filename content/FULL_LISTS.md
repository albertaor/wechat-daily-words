# 全量词表来源与内容状态

## 来源

| 词表 | 来源 | 说明 |
|---|---|---|
| 考研 | `NETEMVocabulary` 2026 考研英语大纲 5530 词 | 带例句、例句翻译、英式音标 |
| 六级 | `qwerty-learner` `CET6_T.json` | 六级核心词表 |
| 托福 | `qwerty-learner` `TOEFL_3_T.json` | 托福备考词表 |
| 雅思 | `qwerty-learner` `IELTS_3_T.json` | 雅思备考词表 |

> **官方性说明**：考研有教育部考试院大纲词表；六级有考试大纲词表；ETS（托福）和 British Council（雅思）**不发布官方词汇表**，所以托福/雅思部分使用权威备考词表，不能严格称为“官方全量”。合并去重后共 8535 词。

## 内容状态

`data/words.json` 每条有 `content_status`：

| 状态 | 含义 | 数量 |
|---|---|---:|
| `full` | 词根拆解 + 词根说明 + 例句 + 短语音标完整 | 532 |
| `partial` | 音标 + 释义 + 例句（来自考研真题例句），词根待补 | 5223 |
| `basic` | 音标 + 释义，词根和例句待补 | 2780 |

页面会对 `partial` / `basic` 显示“词根待补 / 例句待补”，不会伪造内容。

## 重新生成

原始词表放在项目外的 `.vendor/full-lists/`（体积较大，不放进仓库）。把这些文件放好后运行：

```powershell
python scripts/build_full_bank.py
```

会生成：

- `data/words.json`（8535 词）
- `data/full-bank-report.json`

## 分批补全词根/例句

建议按 100–200 词一批，把 `content_status` 不是 `full` 的词导出，按 `CONTENT_SPEC.md` 的字段要求生成，再合并回 `data/words.json`。

补全时优先处理：

1. 即将进入每日 30 词队列的词；
2. 考研高频词；
3. 托福/雅思学术高频词。

未补全的词仍可正常推送：页面显示单词、音标、释义和发音，词根/例句位置显示“待补”。
