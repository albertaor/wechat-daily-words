# 不用 GitHub：Cloudflare Pages + Worker + Server酱

这条路线**不需要 GitHub、不需要服务器、不需要数据库**，全部使用免费额度：

- **Cloudflare Pages**：托管静态 H5（免费）
- **Cloudflare Worker Cron**：每天北京时间 08:00 读取当天 JSON，调用 Server酱
- **Server酱 Turbo**：免费会员每天 5 条，日推 1 条够用

词库使用去重后的 **8535 个六级 / 考研 / 雅思 / 托福词汇**（532 个已有完整词根例句，其余分批补全），每天 30 个新词 + 20 个优先复习词。

> 项目 ZIP 已经预生成 **365 天** 页面，`SITE_URL` 默认为 `https://morning-words.pages.dev/`。如果你也用这个项目名，可以跳过第 3 步直接部署；如果换成别的项目名/域名，请先按第 3 步重新生成，否则页面里的链接和 Worker 读取地址会不一致。

---

## 1. 准备

- [ ] Node.js 18+（`node -v`）
- [ ] Cloudflare 账号：<https://dash.cloudflare.com/sign-up>
- [ ] Server酱 SendKey：<https://sct.ftqq.com/>
- [ ] 关注微信公众号“Server酱”

安装 Wrangler（二选一）：

```powershell
# 方式一：全局安装
npm install -g wrangler

# 方式二：不安装，直接用 npx（本项目脚本用 npx）
npx wrangler --version
```

登录 Cloudflare：

```powershell
npx wrangler login
```

浏览器会打开 Cloudflare 授权页。

---

## 2. 设置 Server酱密钥

```powershell
cd D:\DSH-Project\wechat-daily-words\deploy\cloudflare
npx wrangler secret put SERVERCHAN_SENDKEY
```

粘贴 `SCT...` 开头的 SendKey，回车。

> 这个 Secret 只存在 Cloudflare Worker 里，不会进入代码或网页。

---

## 3. 生成 365 天静态页面

先确定 Pages 地址。项目名假设为 `morning-words`，地址就是：

```text
https://morning-words.pages.dev/
```

生成页面：

```powershell
cd D:\DSH-Project\wechat-daily-words
python scripts/build_year.py `
  --start 2026-12-13 `
  --days 365 `
  --site-url https://morning-words.pages.dev/
```

会生成：

```text
public/
├─ index.html                     首页（起始日）
├─ archive/
│  ├─ 2026-12-13.html
│  ├─ 2026-12-15.html
│  └─ ...
└─ data/
   ├─ 2026-12-13.json              Worker 每天读取这个文件
   ├─ 2026-12-15.json
   └─ ...
```

`--days 365` 会一次性生成一年；每天的新词、复习词、推送数据都已算好。

> 提前生成一年后，Worker 只负责“当天读 JSON + 发 Server酱”，不负责生成页面，所以非常稳定。

---

## 4. 部署静态页面到 Cloudflare Pages

```powershell
cd D:\DSH-Project\wechat-daily-words
npx wrangler pages deploy .\public --project-name morning-words --commit-dirty=true
```

第一次部署会自动创建 Pages 项目。完成后打开：

```text
https://morning-words.pages.dev/
```

检查：

- 首页能打开
- 10 张词卡
- 每个单词/例句有 🔊
- 页面底部“往期词单”能打开

> `--commit-dirty=true` 是为了在没有 Git 仓库的目录里也能直接上传，与 GitHub 无关。

---

## 5. 部署定时 Worker

```powershell
cd D:\DSH-Project\wechat-daily-words\deploy\cloudflare
npx wrangler deploy --var "SITE_URL:https://morning-words.pages.dev/"
```

`wrangler.toml` 里已经配置：

```toml
[triggers]
crons = ["0 0 * * *"]
```

`00:00 UTC` = **北京时间 08:00**。

Worker 会：

1. 计算北京时间当天日期
2. 请求 `https://morning-words.pages.dev/data/YYYY-MM-DD.json`
3. 组装 Markdown
4. POST 到 Server酱
5. 记录日志

---

## 6. 测试

### 6.1 测试 Pages 数据

浏览器打开：

```text
https://morning-words.pages.dev/data/2026-12-13.json
```

应看到 30 个新词、20 个复习词和内容状态。

### 6.2 本地测试 Worker 定时任务

```powershell
cd D:\DSH-Project\wechat-daily-words\deploy\cloudflare
npx wrangler dev --test-scheduled
```

另开一个终端：

```powershell
curl.exe "http://localhost:8787/__scheduled?cron=0+0+*+*+*"
```

如果配置正确，微信会收到一条测试推送。

### 6.3 线上验证

第二天 08:00 看微信是否收到；也可以看 Cloudflare Dashboard → Workers & Pages → `morning-words-push` → Logs。

---

## 7. 一键脚本

项目提供了：

```powershell
powershell -ExecutionPolicy Bypass -File .\deploy\cloudflare\deploy.ps1 `
  -ProjectName morning-words `
  -SiteUrl https://morning-words.pages.dev/ `
  -Days 365
```

它会：

1. 生成 365 天页面
2. 上传 `public/` 到 Pages
3. 部署 Worker

首次使用前仍需先执行：

```powershell
cd deploy/cloudflare
npx wrangler secret put SERVERCHAN_SENDKEY
```

---

## 8. 更新与维护

### 词库更新后

```powershell
python scripts/build_year.py --start 2026-12-13 --days 365 --site-url https://morning-words.pages.dev/
npx wrangler pages deploy .\public --project-name morning-words --commit-dirty=true
```

### 一年后

把 `--start` 改成新的起始日，再生成一年并重新部署。旧归档会一起被替换；如果要保留更久，把 `--days` 设为 730，注意 Pages 免费版 20,000 文件上限（当前每天约 2 个文件，730 天约 1,500 个文件，远低于上限）。

### 修改考试模式

```powershell
python scripts/build_year.py `
  --exam kaoyan `
  --start 2026-12-13 `
  --days 365 `
  --site-url https://morning-words.pages.dev/
```

`--exam` 可选 `mix` / `kaoyan` / `ielts` / `toefl`。

### 修改复习间隔

```powershell
python scripts/build_year.py `
  --review-intervals 1,3,7,14 `
  --start 2026-12-13 `
  --days 365 `
  --site-url https://morning-words.pages.dev/
```

---

## 9. 费用与限制

| 项目 | 免费额度 | 本项目用量 |
|---|---|---|
| Cloudflare Pages | 20,000 文件，单文件 25 MiB | 365 天约 730 个文件，远低于上限 |
| Cloudflare Workers | 免费计划每天 100,000 请求 | 每天 2 个请求（读 JSON + 推送） |
| Cron Trigger | 免费计划支持 | 每天 1 次 |
| Server酱 Turbo | 免费会员每天 5 条 | 每天 1 条 |

> 免费政策可能调整，以 Cloudflare 和 Server酱官网为准。

---

## 10. 常见问题

**Q：没有域名可以吗？**
A：可以，直接用 `https://<project>.pages.dev/`。

**Q：Cloudflare 需要信用卡吗？**
A：Pages 和 Workers 免费计划通常不需要；以注册页为准。

**Q：Worker 在 08:00 准点吗？**
A：Cron 按 UTC 触发，通常很准时；比 GitHub Actions 更稳定。Cloudflare 仍可能因平台调度有几秒到几分钟延迟。

**Q：能完全不用 GitHub 吗？**
A：可以。这条路线从生成、上传到定时推送都不依赖 GitHub。

**Q：词库是哪些？**
A：去重后的 8535 个六级 / 考研 / 雅思 / 托福词；`EXAM_MODE` 可切三科混合或单科。

**Q：艾宾浩斯复习怎么工作？**
A：生成页面时按 D+1 / D+2 / D+4 / D+7 / D+15 算好到期词，每天取最早的 20 个（优先级 SRS）；Worker 只负责推送当天摘要。
