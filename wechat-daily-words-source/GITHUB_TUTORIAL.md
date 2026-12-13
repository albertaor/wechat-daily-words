# 方案 A 详细教程：GitHub Actions + GitHub Pages + Server酱

> 目标：不买服务器、不用 Cloudflare，每天北京时间 08:00 自动生成并推送 30 个新词 + 20 个复习词到个人微信。
>
> 当前项目：8535 个六级/考研/雅思/托福词，起始日 `2026-12-13`，已带艾宾浩斯复习和 365 天页面生成脚本。

---

## 0. 最终效果

部署完成后：

```text
GitHub 仓库
  ├─ 每天 08:00 GitHub Actions 自动运行
  ├─ 生成 30 个新词 + 20 个复习词
  ├─ 更新 public/index.html
  ├─ 部署到 GitHub Pages
  └─ 通过 Server酱发送到个人微信
```

你会得到：

- 一个手机 H5 页面：`https://你的用户名.github.io/仓库名/`
- 每天一条微信推送
- 每个词有音标、释义、词根/例句（有则显示）、🔊 美式发音
- 艾宾浩斯复习区
- 往期归档页

---

## 1. 准备工作

### 1.1 注册 GitHub

打开 <https://github.com/> 注册并登录。

免费账号建议使用 **Public 仓库**：

- GitHub Pages 对公开仓库免费
- GitHub Actions 对公开仓库免费
- 私有仓库的 Pages 可能需要付费

### 1.2 获取 Server酱 SendKey

1. 打开 <https://sct.ftqq.com/>。
2. 用微信扫码登录。
3. 进入 **SendKey** 页面。
4. 复制以 `SCT` 开头的 SendKey。
5. 关注微信公众号 **“Server酱”**，否则收不到消息。

Server酱免费会员每天最多 5 条，我们每天只推 1 条，够用。

### 1.3 确定站点地址

假设：

- GitHub 用户名：`alice`
- 仓库名：`wechat-daily-words`

站点地址就是：

```text
https://alice.github.io/wechat-daily-words/
```

如果仓库名是 `alice.github.io`，地址是：

```text
https://alice.github.io/
```

这个地址后面要填到 `SITE_URL`，必须：

- 和实际 Pages 地址完全一致
- 以 `/` 结尾
- 使用 `https://`

---

## 2. 上传项目到 GitHub

### 2.1 选择上传包

项目提供两个包：

| 包 | 内容 | 适合 |
|---|---|---|
| **源码包**（推荐） | 不含 365 天页面，约 54 个文件 | GitHub 网页上传 |
| [完整包](<D:/DSH-Project/wechat-daily-words.zip>) | 含 365 天页面，约 733 个文件、57 MB | GitHub Desktop / git |

源码包：[wechat-daily-words-source.zip](<D:/DSH-Project/wechat-daily-words-source.zip>)

推荐用源码包上传，然后在 GitHub Actions 里运行一次“生成一年”，页面会自动生成并提交。

如果使用 [完整项目 ZIP](<D:/DSH-Project/wechat-daily-words.zip>)，文件较多，建议用 GitHub Desktop。

### 2.2 新建仓库

1. GitHub 右上角 **+** → **New repository**。
2. 仓库名：`wechat-daily-words`。
3. 选择 **Public**。
4. 不要勾选自动生成 README（项目自带）。
5. 点 **Create repository**。

### 2.3 上传文件（网页方式）

1. 解压源码包。
2. 进入仓库，点 **Add file → Upload files**。
3. 把项目文件夹**里面的内容**拖进去，确保根目录有：
   - `.github/`
   - `scripts/`
   - `data/`
   - `public/`
   - `README.md`
4. 填提交信息，例如 `init: morning words`。
5. 点 **Commit changes**。

注意：

- 不要上传本地 `config.json`（可能有 SendKey）。
- 网页上传一次最多 100 个文件；源码包文件少，没问题。
- 如果使用完整包，请用 GitHub Desktop。

### 2.4 上传文件（GitHub Desktop 方式）

1. 安装 <https://desktop.github.com/>。
2. 登录 GitHub。
3. **File → Add local repository**，选择项目文件夹。
4. 填提交信息，点 **Commit to main**。
5. 点 **Publish repository**，选择 Public。

---

## 3. 开启 GitHub Pages

1. 进入仓库 **Settings**。
2. 左侧点 **Pages**。
3. **Build and deployment → Source** 选择 **GitHub Actions**。
4. 不需要选择主题或分支。

---

## 4. 配置 Variables 和 Secrets

进入：

```text
仓库 → Settings → Secrets and variables → Actions
```

### 4.1 Variables

点 **Variables** → **New repository variable**，添加：

| Name | Value | 必填 |
|---|---|---|
| `SITE_URL` | `https://alice.github.io/wechat-daily-words/` | 是 |
| `PUSH_CHANNEL` | `serverchan` | 建议填 |
| `EXAM_MODE` | `mix` | 可选 |
| `REVIEW_INTERVALS` | `1,2,4,7,15` | 可选 |

`EXAM_MODE` 可选：

- `mix`：考研 + 雅思 + 托福混合
- `kaoyan`：只选考研
- `ielts`：只选雅思
- `toefl`：只选托福

`SITE_URL` 一定要换成你自己的地址，并以 `/` 结尾。

### 4.2 Secret

点 **Secrets** → **New repository secret**：

| Name | Value |
|---|---|
| `SERVERCHAN_SENDKEY` | 你的 `SCT...` SendKey |

Secret 保存后无法再查看，确认粘贴正确。

---

## 5. 第一次运行

### 5.1 打开工作流

1. 进入仓库 **Actions**。
2. 左侧选择 **Daily English Words**。
3. 右侧点 **Run workflow**。

### 5.2 填写参数

第一次建议这样填：

| 参数 | 值 | 说明 |
|---|---|---|
| `start_date` | `2026-12-13` | 生成一年的起始日 |
| `days` | `365` | 一次生成一年 |
| `send_push` | `true` | 首次测试立即发一条微信 |

点 **Run workflow**。

### 5.3 会发生什么

工作流按顺序执行：

1. **Build full year (manual)**：生成 365 天页面
2. **Commit page and archive**：提交 `public/`、`data/`
3. **Configure Pages**：配置 Pages
4. **Upload Pages artifact**：上传站点
5. **Deploy Pages**：部署
6. **Push to WeChat**：发 Server酱

第一次因为要提交约 57 MB 页面，可能需要 2–5 分钟。看到绿色勾即成功。

### 5.4 如果首次不想发微信

把 `send_push` 改成 `false`。

这样只生成和部署页面，不会立刻发消息；下一次定时任务 08:00 会自动推送。

---

## 6. 检查结果

### 6.1 页面

打开：

```text
https://你的用户名.github.io/wechat-daily-words/
```

检查：

- 首页日期是 `2026-12-13`
- 30 张新词卡
- 每个单词有 🔇/🔊 发音按钮
- 有例句的词显示例句和短语音标
- 有“艾宾浩斯复习”区（起始日当天为 0 个）
- 底部“往期词单”能打开

### 6.2 复习效果

打开：

```text
https://你的用户名.github.io/wechat-daily-words/archive/2026-12-21.html
```

应看到：

- 30 个新词
- 20 个复习词
- 复习词标记 `D+1 / D+2 / D+4 / D+7 / D+15`

### 6.3 微信

如果 `send_push=true`，微信会收到一条消息：

- 30 个新词
- 词根/例句（有则显示）
- 复习摘要
- “开始今日学习”链接

点链接进入 H5，点小喇叭试听。

---

## 7. 每天自动运行

工作流里的 cron：

```yaml
- cron: "0 0 * * *"
```

`00:00 UTC` = **北京时间 08:00**。

每天自动：

1. 读取 `data/settings.json` 的 `start_date`
2. 计算当天是第几期
3. 选出 30 个新词 + 20 个复习词
4. 更新 `public/index.html`
5. 部署 Pages
6. 推送 Server酱

你不需要每天操作。

注意：

- GitHub 定时任务可能延迟 1–10 分钟。
- 仓库连续 60 天没有活动，schedule 可能暂停；每天自动提交会保持活跃。
- 需要严格 08:00:00，改用 VPS cron，见 `DEPLOYMENT.md` 第 4 节。

---

## 8. 修改起始日 / 考试模式 / 复习间隔

### 8.1 修改起始日

`data/settings.json`：

```json
{
  "start_date": "2026-12-13",
  "exam_mode": "mix",
  "review_intervals": "1,2,4,7,15",
  "words_per_day": 30,
  "review_limit": 20
}
```

推荐通过工作流修改：

1. Actions → Daily English Words → Run workflow
2. `start_date` 填新日期，例如 `2026-12-14`
3. `days` 填 `365`
4. `send_push` 填 `false`
5. 运行

工作流会更新 `data/settings.json` 并重新生成一年。

### 8.2 修改考试模式

方式一：改仓库 Variable `EXAM_MODE`。

方式二：本地/工作流命令：

```powershell
python scripts/build_year.py `
  --start 2026-12-13 `
  --days 365 `
  --exam kaoyan `
  --site-url https://你的用户名.github.io/wechat-daily-words/
```

### 8.3 修改复习间隔

```powershell
python scripts/build_year.py `
  --start 2026-12-13 `
  --days 365 `
  --review-intervals 1,3,7,14 `
  --site-url https://你的用户名.github.io/wechat-daily-words/
```

默认 `REVIEW_LIMIT=20`，每天只复习最早的 20 个到期词。

---

## 9. 常见问题

### 9.1 页面 404

检查：

- Settings → Pages → Source 是否为 **GitHub Actions**
- `SITE_URL` 是否和实际地址完全一致
- Actions 的 Deploy Pages 是否成功
- 仓库是否 Public

修改后重新运行工作流。

### 9.2 微信没收到

检查：

- 是否关注“Server酱”公众号
- `SERVERCHAN_SENDKEY` 是否填对
- Server酱后台是否有发送记录
- Actions 的 **Push to WeChat** 步骤日志
- 免费额度 5 条/天是否用完

### 9.3 工作流在 git push 失败

可能是分支保护或 Actions 权限：

- Settings → Actions → General → Workflow permissions
- 选择 **Read and write permissions**
- 或允许 `github-actions[bot]` 推送
- 或关闭分支保护

### 9.4 第一次运行超时

57 MB 提交 + Pages 部署可能较慢。重新运行一次即可；已提交的部分不会重复。

### 9.5 GitHub Actions 没有在 08:00 跑

- GitHub schedule 可能延迟几分钟
- 仓库 60 天无活动会暂停 schedule
- 手动运行一次可恢复
- 需要严格准点用 VPS 方案

### 9.6 词根/例句显示“待补”

这是正常的：

- 532 个词有完整词根/例句
- 5223 个词有例句，词根待补
- 2780 个词只有音标/释义，词根/例句待补

页面不会伪造内容。补全方式见 `content/FULL_LISTS.md`。

### 9.7 GitHub 免费额度

- 公开仓库：Pages 免费
- 公开仓库：Actions 免费
- Server酱：免费 5 条/天
- 不需要服务器

---

## 10. 目录与关键文件

```text
.github/workflows/daily.yml      GitHub Actions 每天 08:00
data/words.json                  8535 词全量库
data/settings.json               起始日/考试模式/复习配置
public/index.html                当前首页
public/archive/                  往期页面
scripts/build.py                 单日构建
scripts/build_year.py            一年构建
scripts/push.py                  Server酱推送
DEPLOYMENT.md                    完整部署方案
content/FULL_LISTS.md            词表来源与内容状态
```

---

## 11. 最短流程总结

1. GitHub 新建 Public 仓库
2. 上传源码包
3. Pages Source 选 GitHub Actions
4. Variable：`SITE_URL`、`PUSH_CHANNEL=serverchan`
5. Secret：`SERVERCHAN_SENDKEY`
6. Actions → Run workflow：
   - `start_date=2026-12-13`
   - `days=365`
   - `send_push=true`
7. 等 2–5 分钟
8. 打开 Pages 地址，检查页面和微信
9. 之后每天 08:00 自动运行
