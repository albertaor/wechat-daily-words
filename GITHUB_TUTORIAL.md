# 方案 A 详细教程：GitHub Actions + GitHub Pages + Server酱

> 目标：不买服务器、不用 Cloudflare，每天北京时间 08:00 自动生成并推送 30 个新词 + 20 个复习词到个人微信。
>
> 当前项目：8535 个六级/考研/雅思/托福词，起始日 `2026-12-14`，已带艾宾浩斯复习和 365 天页面生成脚本。

## GitHub 中文界面按钮对照

GitHub 中文界面的翻译可能随版本略有差异，下面用“中文（English）”对照：

| 英文界面 | 中文界面常见显示 |
|---|---|
| Actions | 操作 |
| Run workflow | 运行工作流 |
| Add file | 添加文件 |
| Upload files | 上传文件 |
| Create new file | 创建新文件 |
| Commit changes | 提交更改 |
| Settings | 设置 |
| Pages | 页面 / Pages |
| Build and deployment | 构建和部署 |
| Source | 源 |
| Secrets and variables | 机密和变量 |
| Variables | 变量 |
| Secrets | 机密 |
| New repository variable | 新建仓库变量 |
| New repository secret | 新建仓库机密 |
| Workflow permissions | 工作流权限 |

工作流名称 **Daily English Words**、输入框 **start_date / days / send_push**、以及日志里的 **Build full year (manual)** 等步骤名，是项目作者写在文件里的英文，不会随 GitHub 界面翻译。这是正常的。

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

### 2.3.1 空仓库的界面不一样

刚创建的仓库如果还没有任何文件，页面会显示 **Quick setup**，看不到文件列表，也就看不到 **Add file**。

这时：

1. 在 Quick setup 区域找到蓝色链接 **uploading an existing file**，点它。
2. 进入上传页后，把解压后的**文件夹里面的内容**拖进去。
3. 等文件列表显示完，填提交信息，点 **Commit changes**。

如果仓库里已经有 README，才使用：

```text
Add file → Upload files
```

### 2.3.2 检查 .github 是否上传成功

Workflow 文件在 `.github/workflows/daily.yml`。浏览器上传时，以点开头的隐藏文件夹有时不会被带上。

上传完成后：

1. 回到仓库首页，刷新。
2. 看根目录是否有 `.github` 文件夹。
3. 点 **Actions**，看左侧是否有 **Daily English Words**。

如果没有 `.github`，手动创建：

1. 仓库首页点 **Add file → Create new file**。
2. 文件名填：

   ```text
   .github/workflows/daily.yml
   ```

3. 用记事本打开本地源码包里的 `.github/workflows/daily.yml`。
4. 全选、复制、粘贴到 GitHub 编辑框。
5. 点 **Commit changes**。

完成后 Actions 里应该出现 **Daily English Words**。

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

### 3.1 如果看不到 Source / 界面不一样

先直接打开这个地址（把用户名和仓库名换成你的）：

```text
https://github.com/你的用户名/wechat-daily-words/settings/pages
```

如果页面里没有 **Build and deployment** 或没有 **Source**：

- 仓库可能还是空的：先完成 2.3 上传文件。
- 仓库可能是 Private：免费账号的 Pages 通常需要 Public 仓库，改成 Public 后再看。
- 你当前账号不是仓库管理员：确认是用创建仓库的账号操作。

如果只看到 **Deploy from a branch**，没有 **GitHub Actions** 选项：

- 先确认仓库里已经有文件和一个默认分支（通常是 `main`）。
- 打开 **Settings → Actions → General**，确认 Actions 没有被禁用。
- 完成 2.3 后再刷新 Pages 页面。

选择 **GitHub Actions** 后，不需要再点“Configure”或选模板；项目已经自带 `.github/workflows/daily.yml`，下次运行就会部署。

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

> **不要填 GitHub 仓库地址**，例如 `https://github.com/用户名/仓库名/`。这不是 H5 网站地址。
>
> 正确格式是 `https://用户名.github.io/仓库名/`。填错后，推送里的“开始今日学习”会跳到 GitHub 仓库，而不是手机 H5 页面。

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

也可以直接打开：

```text
https://github.com/你的用户名/wechat-daily-words/actions/workflows/daily.yml
```

### 5.1.1 没有“生成一年”按钮？

没有单独叫“生成一年”的按钮。它的意思是：

> 点 **Run workflow**，把 `start_date` 填成起始日、`days` 填成 `365`，再运行。

界面大概是这样：

```text
仓库顶部：Code  Issues  Pull requests  Actions  ...
                                      ↑ 点 Actions

左侧：Daily English Words
右侧：[Run workflow ▼]
        start_date  2026-12-14
        days        365
        send_push   true
        [Run workflow]
```

### 5.1.2 看不到 Daily English Words

按顺序检查：

1. 仓库根目录是否有 `.github/workflows/daily.yml`。
2. 这个文件是否在默认分支（通常是 `main`）上。
3. `Settings → Actions → General` 里 Actions 是否启用。
4. 当前账号是否是仓库所有者。

如果 `.github` 没上传成功，按 2.3.2 手动创建 `.github/workflows/daily.yml`。

### 5.2 填写参数

第一次建议这样填：

| 参数 | 值 | 说明 |
|---|---|---|
| `start_date` | `2026-12-14` | 生成一年的起始日 |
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

- 首页日期是 `2026-12-14`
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

> 现在“开始今日学习”放在 Server酱消息详情页的最上面，点“查看详情”后无需滑到底部即可点击。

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
  "start_date": "2026-12-14",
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
  --start 2026-12-14 `
  --days 365 `
  --exam kaoyan `
  --site-url https://你的用户名.github.io/wechat-daily-words/
```

### 8.3 修改复习间隔

```powershell
python scripts/build_year.py `
  --start 2026-12-14 `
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

### 9.8 出现 Node.js 20 已弃用警告

如果日志里出现：

```text
Node.js 20 is deprecated...
actions/checkout@v4, actions/configure-pages@v5, actions/deploy-pages@v4...
```

这是 **弃用警告，不是运行失败**。如果工作流最终是绿色勾，部署和推送都已经成功，可以暂时忽略。

项目已经把工作流升级到 Node.js 24 版本：

```text
actions/checkout@v7
actions/setup-python@v7
actions/configure-pages@v6
actions/upload-pages-artifact@v5
actions/deploy-pages@v5
```

如果你已经上传的是旧源码包，可以只更新仓库里的
`.github/workflows/daily.yml`：

1. 打开仓库，进入 `.github/workflows/daily.yml`
2. 点右上角铅笔图标“编辑”
3. 把上面 5 个版本号改掉
4. 在 `path: public` 下面加一行：

   ```yaml
   include-hidden-files: true
   ```

5. 点“提交更改”

如果懒得改，警告不影响当前运行，可以等下次重新上传源码包时一起更新。

### 9.9 点推送链接看到的是 GitHub 仓库，不是 H5 页面

说明 `SITE_URL` 填成了 GitHub 仓库地址，例如：

```text
https://github.com/用户名/仓库名/
```

正确应该是 GitHub Pages 地址：

```text
https://用户名.github.io/仓库名/
```

修改方法：

```text
设置（Settings）→ 机密和变量（Secrets and variables）→ 操作（Actions）→ 变量（Variables）→ 编辑 SITE_URL
```

改成 Pages 地址并保存，然后重新运行一次工作流。

### 9.10 单词有声音，例句没有声音

这是旧版页面的问题：例句使用百度 TTS，百度会检查 `Referer`。从 GitHub Pages 打开页面时，浏览器带的 `Referer` 会让百度返回空内容，导致例句没有声音。

新版已经修复：

- 页面增加 `Referer` 策略，播放音频时不发送来源页地址
- 百度仍失败时，例句会自动退到 Google TTS
- Google 也不可用时，会按单词逐个用有道发音
- 最后才使用浏览器语音

处理方式：

1. 用新版源码包覆盖仓库文件
2. 确认 `scripts/template.html` 里包含：

   ```html
   <meta name="referrer" content="no-referrer">
   ```

3. 重新运行工作流

更新后，在手机上重新打开页面；如果还是没声音，点一下页面空白处再点例句喇叭，检查手机媒体音量。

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
   - `start_date=2026-12-14`
   - `days=365`
   - `send_push=true`
7. 等 2–5 分钟
8. 打开 Pages 地址，检查页面和微信
9. 之后每天 08:00 自动运行

---

## 12. 更新已有仓库：覆盖旧文件

如果你已经部署过，现在要上传新版源码包，不要删除仓库，直接覆盖文件。

### 12.1 推荐方式：GitHub Desktop

适合文件多、要整包覆盖。

1. 安装 GitHub Desktop 并登录。
2. File → Clone repository → 选择 `wechat-daily-words`。
3. 记住克隆到本地的目录。
4. 解压新版源码包。
5. 打开解压后的 `wechat-daily-words-source` 文件夹，全选里面的内容。
6. 复制到克隆目录，Windows 提示时选择“替换目标中的文件”。
7. 打开 GitHub Desktop，查看左侧变更。
8. 填提交信息，点 **Commit to main**。
9. 点 **Push origin**。
10. 到 GitHub Actions 重新运行工作流。

### 12.2 网页方式：只覆盖文件

1. 解压新版源码包。
2. 打开仓库首页。
3. 点 **添加文件（Add file）** → **上传文件（Upload files）**。
4. 打开解压后的 `wechat-daily-words-source` 文件夹，按 `Ctrl+A` 全选，拖进网页。
5. 如果提示文件已存在，确认覆盖。
6. 填提交信息，点 **提交更改（Commit changes）**。
7. 检查仓库根目录是否仍有：

   ```text
   .github/
   scripts/
   data/
   public/
   ```

8. 如果 `.github` 没更新，按 2.3.2 手动更新 `.github/workflows/daily.yml`。
9. 到 **操作（Actions）** 重新运行工作流。

### 12.3 更新后检查

- 首页大标题是“晨间三十词”
- 推送消息详情页顶部有“▶ 开始今日学习 →”
- `SITE_URL` 仍然是 `https://用户名.github.io/仓库名/`
- 工作流 `Build full year` 和 `Push to WeChat` 都是绿色
