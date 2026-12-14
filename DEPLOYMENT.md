# 晨间三十词 · 部署方案

> 适用版本：当前项目（**仅 Server酱、仅美式发音、8535 个考试词 + 30 新/20 复习**）
>
> 推荐方案：**GitHub Actions + GitHub Pages + Server酱**，不需要服务器。
>
> 如果必须严格 08:00:00 推送，使用第 4 节的 **VPS + cron** 方案。
>
> **不用 GitHub**：使用 [CLOUDFLARE.md](CLOUDFLARE.md) 的 Cloudflare Pages + Worker 方案。
>
> 新手按步骤操作：见 [GITHUB_TUTORIAL.md](GITHUB_TUTORIAL.md)。

---

## 0. 先选方案

| 方案 | 适合谁 | 08:00 准点 | 需要服务器 | 维护成本 |
|---|---|---|---|---|
| **A. GitHub Actions + Pages** | 大多数人，想零成本、零运维 | 通常延迟 1–10 分钟 | 不需要 | 最低 |
| **B. VPS + cron + Nginx** | 必须准点、已有服务器/域名 | 准点（取决于 cron） | 需要 | 中等 |
| C. Windows 计划任务 | 电脑长期开机、临时使用 | 准点（电脑需开机） | 不需要，但电脑要在线 | 较高 |

**建议先按 A 上线。** 如果连续观察一周后不能接受延迟，再迁移到 B；页面、词库、推送脚本都不用改。

### 最短路径（方案 A）

1. Server酱 扫码登录，复制 SendKey，关注“Server酱”公众号。
2. 把项目上传到 GitHub 公开仓库。
3. Settings → Pages → Source 选 **GitHub Actions**。
4. 添加 Variable `SITE_URL`、`PUSH_CHANNEL=serverchan`，添加 Secret `SERVERCHAN_SENDKEY`。
5. Actions → **Daily English Words** → **Run workflow**。

---

## 1. 架构与运行流程

```
每天 08:00（北京时间）
        │
        ├─ scripts/build.py
        │    ├─ 从 data/words.json 选出当天 30 个新词 + 20 个复习词
        │    ├─ 生成 public/index.html（今日 H5）
        │    ├─ 生成 public/archive/YYYY-MM-DD.html（永久链接）
        │    └─ 生成 data/today.json（推送数据）
        │
        ├─ GitHub Pages 发布 public/
        │
        └─ scripts/push.py
             ├─ 组装 30 个新词 + 复习摘要 + 音标/词根/例句
             ├─ 发送到 Server酱
             └─ Server酱通过“Server酱”服务号推到个人微信
```

关键点：

- 微信推送里放的是**文字 + 链接**，不是音频控件。
- 点开链接进入 H5，单词和例句旁边的 **🔊 美** 按钮播放美式发音。
- 页面是纯静态 HTML，没有数据库、没有后端服务、没有用户登录。
- 推送链接使用**当天归档页**，第二天的更新不会影响昨天推送的内容。

---

## 2. 前置准备

### 2.1 账号与资源

- [ ] GitHub 账号
- [ ] 一个仓库，建议 **Public**（免费账号的 GitHub Pages 对公开仓库免费）
- [ ] Server酱账号（微信扫码登录）
- [ ] 已关注微信公众号 **“Server酱”**
- [ ] 可选的域名（GitHub Pages 默认域名即可，不强制）

### 2.2 获取 Server酱 SendKey

1. 打开 <https://sct.ftqq.com/>，微信扫码登录。
2. 进入 **SendKey** 页面，复制以 `SCT` 开头的密钥。
3. 关注公众号“Server酱”。
4. 先不要关闭页面，稍后要填到 GitHub Secret。

> SendKey 等同于“发消息权限”，不要发到群里、不要提交到仓库。

### 2.3 确定站点地址

假设：

- GitHub 用户名：`alice`
- 仓库名：`wechat-daily-words`

则默认地址是：

```text
https://alice.github.io/wechat-daily-words/
```

如果仓库名是 `alice.github.io`，地址是：

```text
https://alice.github.io/
```

`SITE_URL` 必须：

- 和实际地址完全一致
- 以 `/` 结尾
- 使用 `https://`

---

## 3. 方案 A：GitHub Actions + Pages（推荐）

### 3.1 上传项目

1. 解压 `wechat-daily-words.zip`。
2. 新建 GitHub 仓库 `wechat-daily-words`。
3. 把**项目文件夹里面的内容**上传到仓库根目录，确保根目录能看到：
   - `.github/`
   - `scripts/`
   - `data/`
   - `public/`
   - `README.md`
4. **不要上传** 本地生成的 `config.json`（里面有 SendKey）。项目只带 `config.example.json`。

> 用 GitHub 网页的 **Add file → Upload files** 即可，不需要本地安装 git。

### 3.2 开启 GitHub Pages

仓库 → **Settings → Pages**：

- **Build and deployment → Source** 选择 **GitHub Actions**。
- 不需要选主题，不需要选分支。

### 3.3 配置 Variables 和 Secrets

仓库 → **Settings → Secrets and variables → Actions**。

#### Variables

| Name | Value | 必填 |
|---|---|---|
| `SITE_URL` | `https://alice.github.io/wechat-daily-words/` | 是 |
| `PUSH_CHANNEL` | `serverchan` | 建议填 |
| `EXAM_MODE` | `mix` / `kaoyan` / `ielts` / `toefl` | 可选，默认 `mix` |
| `REVIEW_INTERVALS` | `1,2,4,7,15` | 可选 |

#### Secrets

| Name | Value | 必填 |
|---|---|---|
| `SERVERCHAN_SENDKEY` | Server酱 SendKey | 是 |

> `SITE_URL` 填错是最常见的 404 原因。先在浏览器打开一次 Pages 地址，确认能访问，再回来填。
>
> 特别注意：不要填 GitHub 仓库地址 `https://github.com/用户名/仓库名/`，要填 GitHub Pages 地址 `https://用户名.github.io/仓库名/`。填错后推送链接会跳到仓库，而不是 H5。

`EXAM_MODE` 控制词库范围：

- `mix`：考研 + 雅思 + 托福混合（默认）
- `kaoyan`：只选考研词
- `ielts`：只选雅思词
- `toefl`：只选托福词

`REVIEW_INTERVALS` 控制艾宾浩斯复习节点，默认 `1,2,4,7,15` 天。30 个新词/天完全到期会达到约 150 个复习词；当前每天只取优先级最高的 **20 个**（最早到期优先），属于“30 新 + 20 复习”的折中 SRS，不保证每词完成 5 次。

### 3.4 首次手动运行

1. 打开仓库 **Actions**。
2. 左侧选择 **Daily English Words**。
3. 点 **Run workflow**，填写：
   - `start_date`：首测留空；重新生成一年填 `2026-12-14`
   - `days`：`365`
   - `send_push`：首测填 `true`，重新生成一年填 `false`
4. 点 **Run workflow**。
5. 等待 1–2 分钟，检查：
   - Build today's page：成功
   - Configure Pages / Deploy Pages：成功
   - Push to WeChat：成功

成功后：

- 微信会收到一条 Server酱消息。
- 点“开始今日学习”进入 H5。
- 页面根地址和归档地址都可以打开。

### 3.5 首次验收

在电脑浏览器检查：

- [ ] `https://<你的站点>/` 返回 200
- [ ] `https://<你的站点>/archive/YYYY-MM-DD.html` 返回 200
- [ ] 页面显示 30 张新词卡；有到期词时显示 20 张复习卡
- [ ] 有例句的词/复习词都有发音按钮
- [ ] 有例句的词都有音标
- [ ] 点 🔊 能播放美式发音
- [ ] 点“连播 30 词”能连续播放新词和例句
- [ ] 点右侧圆圈能标记“已掌握”
- [ ] 微信收到的推送里，30 个新词、词根/例句（有则显示）、音标齐全，并显示 20 个复习摘要
- [ ] 推送里的链接指向当天的 `/archive/...html`

手机微信里再检查一遍：

- [ ] 点链接能打开
- [ ] 点喇叭有声音（先点一下页面，再点喇叭）
- [ ] 页面排版没有横向滚动
- [ ] 分享/收藏后还能打开

### 3.6 重新生成一年、自动更新日期

工作流支持手动传入新的起始日：

1. Actions → Daily English Words → Run workflow
2. `start_date` 填新起始日，例如 `2026-12-14`
3. `days` 填 `365`
4. `send_push` 填 `false`
5. 运行

工作流会调用：

```powershell
python scripts/build_year.py --start 2026-12-14 --days 365
```

并更新 `data/settings.json`：

```json
{
  "start_date": "2026-12-14",
  "exam_mode": "mix",
  "review_intervals": "1,2,4,7,15",
  "words_per_day": 30,
  "review_limit": 20
}
```

之后每天 08:00 的定时任务会：

- 读取 `start_date` 计算期号和词序
- 用当天日期生成/更新 `public/index.html`
- 自动把首页日期更新为当天
- 继续使用 30 新 + 20 复习

### 3.7 定时机制

工作流里的 cron：

```yaml
- cron: "0 0 * * *"
```

GitHub Actions 使用 UTC：

- `00:00 UTC` = **北京时间 08:00**
- 中国没有夏令时，不需要改

注意事项：

- GitHub 的 schedule **可能延迟几分钟**，通常 1–10 分钟。
- 仓库连续 60 天没有活动，schedule 可能被暂停；每天自动提交页面会保持活跃。
- 需要严格 08:00:00，请使用第 4 节 VPS 方案。

### 3.8 工作流会写回仓库

每次运行会提交：

```text
public/index.html
public/archive/...
public/data/...
data/today.json
data/archive/...
data/settings.json
```

提交信息类似：

```text
chore: daily words 2026-12-14
```

如果仓库开了分支保护：

- 允许 `github-actions[bot]` 推送到默认分支，或
- 关闭“Commit page and archive”这一步，只保留 Pages 部署（归档就不会写回仓库）。

---

## 4. 方案 B：VPS + cron（严格 08:00）

适合已有 VPS/云服务器、并且希望秒级准点的人。页面由 VPS 上的 Nginx 直接提供，不再依赖 GitHub Pages。

### 4.1 服务器要求

- Ubuntu 22.04/24.04 或同类 Linux
- 1 核 1G 即可
- Python 3.10+
- Nginx
- 可选：域名 + HTTPS

### 4.2 上传并安装

```bash
sudo mkdir -p /opt/wechat-daily-words
# 把项目文件上传/解压到 /opt/wechat-daily-words
cd /opt/wechat-daily-words
python3 --version
chmod +x deploy/run_daily.sh
```

本项目**没有第三方 Python 依赖**，不需要 `pip install`。

### 4.3 配置

```bash
cd /opt/wechat-daily-words
cp config.example.json config.json
nano config.json
chmod 600 config.json
```

填：

```json
{
  "site_url": "https://words.example.com/",
  "push_channel": "serverchan",
  "serverchan_sendkey": "你的 SendKey",
  "exam_mode": "mix",
  "review_intervals": "1,2,4,7,15"
}
```

### 4.4 首次运行

```bash
cd /opt/wechat-daily-words
./deploy/run_daily.sh
```

检查：

- `public/index.html` 已更新
- 微信收到 Server酱消息
- 浏览器能打开 `public/index.html`

### 4.5 Nginx

```nginx
server {
    listen 80;
    server_name words.example.com;

    root /opt/wechat-daily-words/public;
    index index.html;

    location / {
        try_files $uri $uri/ =404;
    }
}
```

```bash
sudo nginx -t
sudo systemctl reload nginx
```

HTTPS 可用 Certbot：

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d words.example.com
```

### 4.6 cron 准点

```bash
crontab -e
```

加入：

```cron
CRON_TZ=Asia/Shanghai
0 8 * * * cd /opt/wechat-daily-words && ./deploy/run_daily.sh >> /var/log/morning-words.log 2>&1
```

如果系统不支持 `CRON_TZ`，先把服务器时区设为上海：

```bash
sudo timedatectl set-timezone Asia/Shanghai
```

然后使用：

```cron
0 8 * * * cd /opt/wechat-daily-words && ./deploy/run_daily.sh >> /var/log/morning-words.log 2>&1
```

### 4.7 VPS 验收

- [ ] `curl -I https://words.example.com/` 返回 200
- [ ] `curl -I https://words.example.com/archive/YYYY-MM-DD.html` 返回 200
- [ ] 手动执行 `./deploy/run_daily.sh` 能收到微信
- [ ] 第二天 08:00 自动收到
- [ ] `tail -f /var/log/morning-words.log` 无报错
- [ ] 重启服务器后 cron 仍然生效

> VPS 方案下 `run_daily.sh` 只有在项目目录是 git 仓库时才会执行 git 提交；普通目录会跳过，不会报错。

---

## 5. 上线检查清单

### 5.1 部署前

- [ ] `data/words.json` 存在，且至少 8500 条（去重后的六级/考研/雅思/托福词）
- [ ] `data/words.json` 每条都有 `word / ipa / root / phrase / phrase_ipa`
- [ ] `scripts/build.py` 能在本地生成页面
- [ ] `python -m unittest discover -s tests -v` 通过
- [ ] 没有把 `config.json` 上传到仓库
- [ ] Server酱 SendKey 已准备好

### 5.2 部署后

- [ ] Actions 工作流成功
- [ ] Pages 地址能打开
- [ ] 页面 30 张新词卡
- [ ] 30 张新词卡 + 20 张到期复习卡
- [ ] 每个单词/例句有发音按钮
- [ ] 10 个单词音标 + 10 个短语音标
- [ ] 微信收到推送
- [ ] 推送链接指向当天归档
- [ ] 手机微信里能播放声音

### 5.3 第二天

- [ ] 08:00 左右收到第二条
- [ ] 页面日期变成当天
- [ ] 前一天归档仍能打开
- [ ] 没有重复收到同一条

---

## 6. 日常运维

### 6.1 每天

- 看微信是否收到；没收到先看 Actions 的 **Push to WeChat** 步骤。
- 点链接确认页面不是 404。

### 6.2 每周

- 看 Actions 最近 7 次运行是否都成功。
- 看 Server酱后台的推送日志有没有失败。
- 看页面音频是否正常（第三方 TTS 偶尔会波动）。

### 6.3 每月

- 检查 GitHub Actions schedule 是否仍启用。
- 检查 Server酱 SendKey 是否被重置、当天额度是否足够。
- 备份 `data/words.json` 和 `public/archive/`。
- 如果 SendKey 泄露，立即在 Server酱重置，并更新 GitHub Secret。

### 6.4 词库扩容

当前是 8535 词；532 个完整词根例句，其余按 `content_status` 分批补全。扩容：

1. 编辑 `data/words.json`，追加同结构对象。
2. 给新词填 `root_family`（同一天不会重复同一词根）。
3. 重新生成页面：

   ```powershell
   python scripts/build.py --date 2026-12-14 --site-url https://你的站点/
   ```

4. 跑测试：

   ```powershell
   python -m unittest discover -s tests -v
   ```

5. 提交/部署。

也可以改 `content/batch-*.json` 后运行：

```powershell
python scripts/build_bank.py
```

### 6.5 修改期号起点

```powershell
$env:WORDS_PER_DAY="30"
$env:START_DATE="2026-12-14"
$env:REVIEW_LIMIT="20"
python scripts/build.py
```

`data/settings.json` 保存起始日、考试模式、复习间隔；`START_DATE` 可临时覆盖。`START_DATE` 同时决定“第几期”和排期起点。

---

## 7. 故障排查

| 现象 | 优先检查 | 处理 |
|---|---|---|
| 页面 404 | Pages Source 是否为 GitHub Actions | Settings → Pages 改为 GitHub Actions，重新部署 |
| 推送链接 404 | `SITE_URL` 是否完全正确、以 `/` 结尾 | 改成实际 Pages 地址，重跑 workflow |
| 推送链接打开的是 GitHub 仓库 | `SITE_URL` 填成了 `github.com/用户名/仓库名/` | 改成 `https://用户名.github.io/仓库名/`，重跑 workflow |
| 微信没收到 | 是否关注“Server酱” | 关注公众号；看 Server酱推送日志 |
| Server酱返回 `code` 非 0 | SendKey 错误/失效、额度或频率限制 | 重新复制 SendKey；免费会员每天 5 条，日推 1 条够用 |
| Server酱返回 429 | 24 小时请求过多 | 停止调用，24 小时后恢复；检查是否有重试循环 |
| Actions 成功但没推送 | `PUSH_CHANNEL`、Secret 是否为空 | 检查 Variables/Secrets，重跑 |
| Actions 失败在 git push | 分支保护/权限 | 允许 `github-actions[bot]`，或关闭提交步骤 |
| Actions 定时不跑 | schedule 被暂停/仓库无活动 | 手动运行一次；保持每日提交 |
| 喇叭没声音 | 是否先点了页面、媒体音量 | 先点页面再点喇叭；检查网络/音量 |
| 例句没声音 | 百度 TTS 波动 | 会自动切 Google/系统语音；稍后重试 |
| 页面样式错乱 | 微信缓存 | 关闭页面重新打开，或清理微信缓存 |
| VPS 页面 404 | Nginx root 是否指向 public | 检查 `root /opt/wechat-daily-words/public;` |
| VPS 不推送 | config/SendKey/时区 | 手动跑 `run_daily.sh` 看日志 |

---

## 8. 安全与合规

- **SendKey 只放 Secret**：不要写进 `README`、代码、截图、聊天记录。
- `config.json` 已被 `.gitignore` 忽略；本地使用后不要上传。
- Server酱 SendKey 具备发消息权限，泄露后立即重置。
- 页面是公开静态页，不要放个人隐私、手机号、OpenID 等。
- 例句/单词会发送到有道、百度、Google 的公开 TTS 接口；只包含公开学习内容，不要放敏感文本。
- 公开 TTS 接口适合个人学习，不保证 SLA；商业用途请换有授权、有 SLA 的 TTS。
- CMUdict 及转写音标遵循 CC BY-SA 3.0，详见 `data/CMUdict-LICENSE.txt` 和 `data/CMUdict-NOTICE.txt`。

---

## 9. 回滚方案

### 9.1 停止自动推送

1. GitHub → Actions → Daily English Words。
2. 右上角 **...** → **Disable workflow**。

这样不会继续生成/推送，但已部署页面还在。

### 9.2 回滚页面

- 在 GitHub 找到上一条 `chore: daily words ...` 提交。
- 使用 **Revert** 生成反向提交，或手动恢复 `public/index.html`。
- 重新运行 workflow 部署。

### 9.3 SendKey 泄露

1. Server酱后台重置 SendKey。
2. 更新 GitHub Secret `SERVERCHAN_SENDKEY`。
3. 检查 Actions 日志有没有打印 SendKey（本项目不会打印）。
4. 检查仓库历史，删除误提交的 `config.json`。

### 9.4 VPS 回滚

```bash
cd /opt/wechat-daily-words
git status
git log --oneline -5
git revert <commit>
./deploy/run_daily.sh
```

如果没有 git，保留一份 `public/` 和 `data/words.json` 的备份即可。

---

## 10. 成本与时间

| 项目 | 成本 | 说明 |
|---|---|---|
| GitHub 仓库 | 免费 | 公开仓库 |
| GitHub Pages | 免费 | 公开仓库 |
| GitHub Actions | 免费额度 | 每天一次，远低于额度 |
| Server酱 | 免费额度 | 免费会员每天 5 条，日推 1 条够用 |
| 域名 | 可选，约 ¥30–60/年 | 不用域名也可 |
| VPS（可选） | 约 ¥5–20/月 | 仅严格准点方案需要 |

首次部署预计 **15–30 分钟**；之后每天自动运行，不需要人工。

---

## 11. 最终建议

1. **先用方案 A 上线**：成本最低，维护最少。
2. 手动跑一次，确认页面、喇叭、Server酱 都正常。
3. 观察 3–7 天的 08:00 到达时间。
4. 如果不能接受几分钟延迟，再迁移到方案 B（VPS + cron）。
5. 无论哪种方案，SendKey 都只放在 Secret / `config.json`，不要进仓库。

---

## 附录：常用命令

### 本地生成页面

```powershell
cd D:\DSH-Project\wechat-daily-words
python scripts/build.py --date 2026-12-14 --site-url https://你的站点/
```

### 本地预览

```powershell
python -m http.server 8000 -d public
```

打开 <http://localhost:8000/>。

### 只预览推送

```powershell
python scripts/push.py --dry-run
```

输出在 `outbox/`。

### 运行测试

```powershell
python -m unittest discover -s tests -v
```

### 查看文件结构

```text
wechat-daily-words/
├─ .github/workflows/daily.yml
├─ config.example.json
├─ content/
├─ data/
│  ├─ words.json
│  ├─ today.json
│  └─ archive/
├─ deploy/
│  ├─ run_daily.ps1
│  ├─ run_daily.sh
│  └─ install-task.ps1
├─ public/
│  ├─ index.html
│  └─ archive/
├─ scripts/
│  ├─ build.py
│  ├─ push.py
│  ├─ build_bank.py
│  ├─ ipa.py
│  └─ template.html
└─ tests/test_site.py
```
