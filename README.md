# 晨间三十词 · WeChat Daily Words

每天 **08:00** 自动生成并推送 30 个新英语单词 + 20 个艾宾浩斯复习词到微信。完整词条包含：

- 美式音标（单词 + 例句）
- 词根拆解、词根记忆说明
- 一句自然英文例句 + 中文翻译
- 单词和例句旁边有 **🔊 小喇叭**，点击播放美式发音

页面是为手机微信内置浏览器设计的单页 H5，打开推送卡片里的链接即可学习。

> 微信模板消息本身不能运行 JavaScript，也不能在消息里放可点击的音频按钮。所以推送负责“提醒 + 当天词单”，点开后进入 H5，单词和例句旁边的小喇叭负责“即点即听”。这是微信生态里稳定可行的做法。

> 从零上线的完整步骤、验收清单和故障排查见 [DEPLOYMENT.md](DEPLOYMENT.md)。

> 按步骤操作的详细教程见 [GITHUB_TUTORIAL.md](GITHUB_TUTORIAL.md)。

> **不想用 GitHub？** 见 [CLOUDFLARE.md](CLOUDFLARE.md)：Cloudflare Pages + Worker + Server酱，全程免费、无需 GitHub、无需服务器。

| 部署方式 | 需要 GitHub | 需要服务器 | 费用 |
|---|---|---|---|
| GitHub Actions + Pages | 是 | 否 | 免费 |
| Cloudflare Pages + Worker | 否 | 否 | 免费 |

---

## 1. 效果与结构

```
每天 08:00
   │
   ├─ scripts/build.py       选出当天的 30 个新词 + 20 个复习词
   │    ├─ public/index.html          今日页面（手机 H5）
   │    ├─ public/archive/YYYY-MM-DD.html  当日永久链接
   │    └─ data/today.json           推送用的结构化数据
   │
   ├─ GitHub Pages 部署 public/
   │
   └─ scripts/push.py        通过 Server酱推送到个人微信
        └─ 微信消息：30 个新词 + 复习摘要 + 音标/释义/词根/例句 + “开始今日学习”链接
```

- **词库**：`data/words.json`，8535 个去重后的六级/考研/雅思/托福词；其中 532 个已有完整词根例句，其余按批次补全。
- **考试模式**：`mix`（默认，三科混合）/ `kaoyan` / `ielts` / `toefl`。
- **排期**：按词根族轮转，每天 30 个新词、30 个不同词根；循环长度随所选考试词池变化。
- **艾宾浩斯复习**：新词在 D+1 / D+2 / D+4 / D+7 / D+15 进入复习；每天自动生成“今日复习”区。
- **零第三方 Python 依赖**：只用标准库，GitHub Actions 直接运行。
- **音频**：每个单词和例句一个喇叭。单词用有道 `type=2`，例句用百度 `lan=en`；失败时切到 Google `en-US` 或浏览器 `speechSynthesis`。

---

## 2. 最快上手：GitHub Actions + Server酱（推荐）

不需要服务器，不需要一直开电脑。需要一个 GitHub 账号和一个 Server酱 SendKey。

### 2.1 获取 Server酱 SendKey

1. 打开 <https://sct.ftqq.com/>，用微信扫码登录。
2. 进入 **SendKey** 页面，复制以 `SCT` 开头的密钥。
3. 关注微信公众号 **“Server酱”**，否则收不到消息。

Server酱会把消息推到你的个人微信（通过它的服务号）。免费会员每天最多 5 条，日推 1 条完全够用；新用户还有 7 天全功能试用。

### 2.2 上传项目到 GitHub

1. 新建一个仓库，例如 `wechat-daily-words`（免费账号建议设为 **Public**，GitHub Pages 对公开仓库免费）。
2. 把本项目整个文件夹上传到仓库根目录。用 GitHub 网页的 **Add file → Upload files** 也可以，不需要本地安装 git。
3. 打开仓库 **Settings → Pages**：
   - **Build and deployment → Source** 选择 **GitHub Actions**。
4. 打开 **Settings → Secrets and variables → Actions**：

   **Variables**（不是 Secrets）：

   | Name | Value |
   |---|---|
   | `PUSH_CHANNEL` | `serverchan` |
   | `SITE_URL` | `https://你的用户名.github.io/wechat-daily-words/` |
   | `EXAM_MODE` | `mix` / `kaoyan` / `ielts` / `toefl`（可选，默认 mix） |
   | `REVIEW_INTERVALS` | `1,2,4,7,15`（可选） |

   > `SITE_URL` 必须和实际 Pages 地址完全一致，并且以 `/` 结尾。如果仓库名是 `你的用户名.github.io`，地址就是 `https://你的用户名.github.io/`。
   >
   > 不要填 `https://github.com/你的用户名/仓库名/`；那是仓库地址。填成仓库地址后，推送里的链接会打开 GitHub 仓库，而不是 H5 页面。

   **Secrets**：

   | Name | Value |
   |---|---|
   | `SERVERCHAN_SENDKEY` | 上一步复制的 SendKey |

5. 打开 **Actions → Daily English Words → Run workflow**：
   - 只想构建当天：`start_date` 留空，`send_push` 填 `true` 可立即测试推送。
   - 想一次生成一年：`start_date` 填 `2026-12-14`，`days` 填 `365`，`send_push` 填 `false`。
6. 等 1–2 分钟，检查 Pages 页面；如果 `send_push=true`，微信会收到推送。

### 2.4 重新生成一年并自动更新日期

`data/settings.json` 保存当前起始日：

```json
{
  "start_date": "2026-12-14",
  "exam_mode": "mix",
  "review_intervals": "1,2,4,7,15",
  "words_per_day": 30,
  "review_limit": 20
}
```

重新生成一年：

1. Actions → Daily English Words → Run workflow
2. `start_date` 填新的起始日，例如 `2026-12-14`
3. `days` 填 `365`
4. `send_push` 填 `false`（避免手动生成时立刻发一条）
5. 运行

工作流会：

- 用 `scripts/build_year.py --start <新日期> --days 365` 生成 365 天页面和 JSON
- 更新 `data/settings.json` 的 `start_date`
- 提交并部署 GitHub Pages
- 之后每天 08:00 的定时任务继续读取这个起始日，自动把首页更新为当天日期

### 2.3 自动时间

工作流里的 cron 是：

```yaml
- cron: "0 0 * * *"
```

GitHub Actions 使用 UTC，`00:00 UTC` 就是 **北京时间 08:00**（中国没有夏令时）。

> GitHub 的定时任务可能延迟几分钟启动，通常 1–10 分钟内。要严格 08:00:00，请用第 4 节的 Windows 计划任务或 VPS cron。

---

## 3. 本地预览与调试

### 3.1 生成今天的页面

```powershell
cd wechat-daily-words
python scripts/build.py --site-url http://localhost:8000/
```

生成：

- `public/index.html`
- `public/archive/2026-12-14.html`
- `data/today.json`

### 3.2 在电脑/手机浏览器里看

```powershell
python -m http.server 8000 -d public
```

打开 <http://localhost:8000/>。手机和电脑在同一 Wi-Fi 时，也可以用电脑局域网 IP 打开，例如 `http://192.168.1.20:8000/`。

### 3.3 只预览推送内容，不发微信

```powershell
python scripts/push.py --dry-run
```

会在 `outbox/` 里生成当天的 `.html` 和 `.md` 预览。

### 3.4 生成指定日期

```powershell
python scripts/build.py --date 2026-12-14 --site-url http://localhost:8000/
```

同一天多次生成，词单是固定的（按日期确定性排期），不会每次刷新都换词。

---

## 4. 严格 08:00：Windows 计划任务 / VPS cron

### 4.1 Windows 计划任务

前提：08:00 时电脑开机、联网、当前用户已登录。页面需要已经托管在公网（例如 GitHub Pages），本机只负责“生成 + 推送 + git push”。

1. 复制配置：

   ```powershell
   Copy-Item config.example.json config.json
   notepad config.json
   ```

   填入：

   ```json
   {
     "site_url": "https://你的用户名.github.io/wechat-daily-words/",
     "push_channel": "serverchan",
     "serverchan_sendkey": "你的 SendKey",
     "exam_mode": "mix",
     "review_intervals": "1,2,4,7,15"
   }
   ```

2. 手动跑一次：

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\deploy\run_daily.ps1
   ```

   如果本机装了 git，脚本会顺便提交并推送 `public/` 和 `data/`；没有 git 就只生成和推送，页面需要另外同步。

3. 注册每天 08:00 的任务（管理员 PowerShell）：

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\deploy\install-task.ps1
   ```

4. 测试：

   ```powershell
   Start-ScheduledTask -TaskName MorningWordsDaily
   ```

### 4.2 Linux VPS cron

```cron
0 8 * * * cd /opt/wechat-daily-words && /usr/bin/python3 scripts/build.py && /usr/bin/python3 scripts/push.py >> /var/log/morning-words.log 2>&1
```

VPS 时区设为 `Asia/Shanghai`，或者把 `0 8` 换成对应 UTC 时间。

### 4.3 只想要“推送”，页面已经托管好

如果 `public/` 已经由别的服务托管，且 `SITE_URL` 指向它，那么每天只需要：

```powershell
python scripts/build.py   # 更新本地 public
python scripts/push.py    # 推送
```

如果页面不在本机更新，推送链接会指向旧页面；所以要么让本机 `git push`，要么让托管平台每天拉取新文件。

---

## 5. Server酱 配置

本项目只保留 **Server酱** 一个推送通道：个人微信扫码关注公众号即可接收，不需要企业微信、不需要服务器。

支持环境变量（优先级更高）和 `config.json` 两种配置。GitHub Actions 用 Variables/Secrets 注入。

| 配置项 | 环境变量 | 说明 |
|---|---|---|
| 推送通道 | `PUSH_CHANNEL` | 固定填 `serverchan` |
| SendKey | `SERVERCHAN_SENDKEY` | Server酱后台 SendKey 页面复制的密钥 |
| 页面地址 | `SITE_URL` | 例如 `https://name.github.io/wechat-daily-words/` |
| 考试模式 | `EXAM_MODE` | `mix` / `kaoyan` / `ielts` / `toefl`，默认 `mix` |
| 复习间隔 | `REVIEW_INTERVALS` | 默认 `1,2,4,7,15` 天 |

本地示例：

```powershell
$env:PUSH_CHANNEL="serverchan"
$env:SERVERCHAN_SENDKEY="xxxx"
$env:SITE_URL="https://name.github.io/wechat-daily-words/"
python scripts/push.py
```

只预览、不发微信：

```powershell
python scripts/push.py --dry-run
```

> `config.json` 已被 `.gitignore` 忽略，不会误提交 SendKey。GitHub 上请用 Secret，不要直接把 SendKey 写进仓库。

### 5.1 考试模式与艾宾浩斯复习

```powershell
# 三科混合（默认）
python scripts/build.py --exam mix

# 只推考研 / 雅思 / 托福
python scripts/build.py --exam kaoyan
python scripts/build.py --exam ielts
python scripts/build.py --exam toefl
```

复习间隔默认是 `1,2,4,7,15` 天。以 30 个新词/天计算，完全到期会达到约 150 个复习词；当前每天只取 **优先级最高的 20 个**（最早到期优先），这是“30 新 + 20 复习”的折中方案，不保证每词完成 5 次。

```powershell
# 自定义复习节点
python scripts/build.py --review-intervals 1,3,7,14

# 只展示前 N 个到期词（0 = 全部）
$env:REVIEW_LIMIT="20"
```

---

## 6. 词库与自定义

### 6.1 数据结构

`data/words.json` 是数组，每项：

```json
{
  "word": "inspect",
  "ipa": "/ɪnˈspɛkt/",
  "pos": "v.",
  "meaning": "检查；视察",
  "root": "spect = 看",
  "root_parts": [
    {"part": "in-", "meaning": "向内"},
    {"part": "-spect-", "meaning": "看"}
  ],
  "root_note": "in（向内）+ spect（看）→ 往里面仔细看 → 检查、视察。",
  "phrase": "The police came to inspect the damaged building.",
  "phrase_ipa": "/ðə pəˈlis keɪm tə ɪnˈspɛkt ðə ˈdæmədʒd ˈbɪldɪŋ/",
  "phrase_cn": "警察来检查受损的建筑物。",
  "level": "CET6",
  "root_family": "spect",
  "exam_tags": ["考研", "雅思", "托福"],
  "content_status": "full"
}
```

- `root_family` 只用于排期去重（同一天不出现同一词根），页面不显示。
- `exam_tags` 决定考试模式：`考研` / `雅思` / `托福`；CET4 基础词可以留空。
- 音标统一用 `/.../`，短语音标覆盖整句。
- `word` 必须唯一。

### 6.2 全量词表说明

- **考研**：以 2026 考研英语大纲 5530 词为基础，过滤纯功能词后约 5400+。
- **六级**：CET6 核心词表。
- **托福 / 雅思**：ETS 和 British Council 不发布官方词汇表，使用权威备考词表；不能严格称为“官方全量”。
- 合并去重后共 **8535 词**。

每条词有 `content_status`：

| 状态 | 含义 | 当前数量 |
|---|---|---:|
| `full` | 词根 + 例句 + 音标完整 | 532 |
| `partial` | 有音标、释义和例句，词根待补 | 5223 |
| `basic` | 有音标、释义，词根和例句待补 | 2780 |

页面会对 `partial` / `basic` 显示“词根待补 / 例句待补”。补全流程见 `content/` 下的规范，生成后合并回 `data/words.json` 即可。

完整来源与重建说明见 [content/FULL_LISTS.md](content/FULL_LISTS.md)。

### 6.3 添加自己的词

直接编辑 `data/words.json`，追加同样结构的对象即可。新增词也建议填 `root_family`，否则排期时会用 `root` 的第一个词根作为分组键。

### 6.4 重新生成词库（开发用）

`content/batch-*.json` 是编写阶段的 12 批原始词条，`content/CONTENT_SPEC.md` 是编写规范。合并、去重、用 CMUdict 校正音标：

```powershell
python scripts/build_bank.py
```

- 需要 `data/cmudict.dict`（已附带，CMUdict 0.7a）。
- 会生成 `data/word-bank-report.json`，列出重复词、缺失字段、CMUdict 未覆盖的短语。
- 没有 CMUdict 时会保留原词条里的音标。

### 6.5 调整数量/起始日

```powershell
$env:WORDS_PER_DAY="30"
$env:START_DATE="2026-12-14"
$env:REVIEW_LIMIT="20"
python scripts/build.py
```

日常运行的起始日、考试模式、复习间隔保存在 `data/settings.json`；`START_DATE` 环境变量可临时覆盖。`START_DATE` 决定“第几期”编号，也决定排期起点。

---

## 7. 页面里的交互

- **🔊 单词喇叭**：有道词典美式发音 `type=2`。
- **🔊 例句喇叭**：百度翻译美式 TTS `lan=en`；失败自动切到 Google `en-US` 或浏览器语音。
- **连播 30 词**：依次播放 30 个单词 + 30 个例句，可随时停止。
- **右侧圆圈 ✓**：标记“已掌握”，进度存 `localStorage`，按日期隔离。
- **往期词单**：`/archive/` 下按日期保存，推送链接永远指向当天归档页，不会因为第二天更新而“串页”。

微信内置浏览器限制：

- 音频必须在用户点击后播放，所以没有做“进页面自动播”。
- 个别旧版微信/iOS 对 TTS 支持不完整；单词优先用 MP3，例句失败会退到系统语音。
- 例句美音优先使用百度 `lan=en`，国内网络可直接播放；百度失败时才切 Google `en-US` 或手机系统语音。
- 如果完全没声音，先点一下页面任意空白处再点喇叭，确认手机媒体音量不是静音。

---

## 8. 目录说明

```text
wechat-daily-words/
├─ .github/workflows/daily.yml   GitHub Actions：每天 08:00 构建、部署、推送
├─ config.example.json           配置模板（复制为 config.json）
├─ LICENSE                       MIT（代码与模板）
├─ GITHUB_TUTORIAL.md            方案 A 详细教程
├─ DEPLOYMENT.md                 完整部署方案与上线检查清单
├─ CLOUDFLARE.md                 无 GitHub 部署方案（Cloudflare + Server酱）
├─ content/                      12 批原始词条与编写规范
├─ data/
│  ├─ words.json                 8535 词全量词库（六级/考研/雅思/托福）
│  ├─ cmudict.dict               CMU 发音词典（音标校正用）
│  ├─ today.json                 当天推送数据
│  └─ archive/                   每天的数据快照
├─ deploy/
│  ├─ run_daily.ps1              本地生成 + 推送 + 可选 git push
│  ├─ install-task.ps1           Windows 每天 08:00 计划任务
│  └─ cloudflare/                无 GitHub：Pages + Worker 定时推送
├─ public/
│  ├─ index.html                 今日 H5
│  ├─ archive/                   往期 H5
│  └─ data/                      每日 JSON（Cloudflare Worker 读取）
├─ scripts/
│  ├─ build.py                   选词、渲染页面、写归档
│  ├─ push.py                    Server酱推送
│  ├─ build_bank.py              合并/校正词库
│  ├─ ipa.py                     CMUdict → IPA
│  └─ template.html              页面模板（内联 CSS/JS）
└─ tests/test_site.py            离线校验
```

---

## 9. 自检

```powershell
python -m unittest discover -s tests -v
```

会检查：

- 词库 8535 条、无重复；考研/雅思/托福标签齐全
- 连续 36 天每天 30 个新词、同一天不重复词根
- 页面 30 张新词卡 + 20 张艾宾浩斯复习卡；音标/喇叭/例句按内容显示
- 推送消息包含 30 个新词、20 个复习摘要和当天归档链接

---

## 10. 常见问题

**Q：微信收到了推送，但点链接 404？**
A：`SITE_URL` 填错，或 GitHub Pages 还没部署完成。先手动打开 `https://用户名.github.io/仓库名/` 确认。工作流里先部署再推送，正常不会 404。

**Q：Server酱返回 `code` 不是 0，或手机没收到？**
A：确认关注了“Server酱”公众号；检查 Server酱后台的推送日志；免费会员每天 5 条，确认额度没有用完；`title` 不能包含换行符。

**Q：GitHub Actions 没有在 08:00 跑？**
A：定时任务可能延迟几分钟；仓库连续 60 天无活动会被暂停 schedule，日常提交会保持活跃。需要严格准点请用 Windows/VPS 方案。

**Q：小喇叭没声音？**
A：先点一下页面（微信要求用户手势），再点喇叭；检查媒体音量；例句 TTS 失败会自动退到浏览器语音。单词和例句的音标仍然正常显示。

**Q：发音是美式吗？**
A：只保留美式发音。单词用有道 `type=2`，例句用百度 `lan=en`，音标也是美式。

**Q：能在推送消息里直接点喇叭吗？**
A：不能。微信模板消息不支持 JS/音频控件。推送里放链接，页面里放喇叭，是稳定且符合微信规则的做法。

---

## 11. 音频与词典来源

- 单词发音：有道词典公开 TTS 接口 `dict.youdao.com/dictvoice`（`type=2` 美音）
- 例句发音：百度翻译公开 TTS 接口 `fanyi.baidu.com/gettts`（`lan=en` 美音）
- 备用：Google Translate TTS `en-US`、浏览器 `SpeechSynthesis`
- 音标校正：CMU Pronouncing Dictionary 0.7a（npm `cmudict@1.0.2`，CC BY-SA 3.0；见 `data/CMUdict-LICENSE.txt` 与 `data/CMUdict-NOTICE.txt`）

这些公开接口适合个人学习使用，不保证长期稳定；如果用于商业产品，请替换成有授权、有 SLA 的 TTS 服务。

---

## 12. 许可

项目代码以 MIT 许可发布，可自由修改自用（见 `LICENSE`）。词库文字为学习用途整理；`data/cmudict.dict` 及由它转写出的音标遵循 CC BY-SA 3.0，详见 `data/CMUdict-LICENSE.txt` 与 `data/CMUdict-NOTICE.txt`。
