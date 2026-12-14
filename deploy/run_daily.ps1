param(
  [switch]$NoGit,
  [string]$Date = ""
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$env:PYTHONIOENCODING = "utf-8"

$python = (Get-Command python -ErrorAction SilentlyContinue)
if (-not $python) {
  throw "找不到 python，请先安装 Python 3.10+ 并加入 PATH。"
}

if ($Date) {
  python scripts/build.py --date $Date
} else {
  python scripts/build.py
}
if ($LASTEXITCODE -ne 0) { throw "生成页面失败。" }

python scripts/push.py
if ($LASTEXITCODE -ne 0) { throw "推送失败。" }

if (-not $NoGit) {
  $git = Get-Command git -ErrorAction SilentlyContinue
  if ($git -and (Test-Path (Join-Path $root ".git"))) {
    git add public data/today.json data/archive
    $changes = git status --porcelain
    if ($changes) {
      git commit -m "chore: daily words $(Get-Date -Format 'yyyy-MM-dd')"
      git push
    } else {
      Write-Host "没有需要提交的页面变更。"
    }
  } else {
    Write-Host "未安装 git 或当前不是 git 仓库，跳过提交；请用 GitHub Actions 或手动同步 public/。"
  }
}

Write-Host "完成。"
