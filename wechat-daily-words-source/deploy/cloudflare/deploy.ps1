param(
  [string]$ProjectName = "morning-words",
  [string]$SiteUrl = "https://morning-words.pages.dev/",
  [int]$Days = 365,
  [string]$Start = (Get-Date -Format "yyyy-MM-dd"),
  [switch]$SkipBuild
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root
$env:PYTHONIOENCODING = "utf-8"

if (-not $SkipBuild) {
  Write-Host "Generating $Days days of static pages..."
  python scripts/build_year.py --start $Start --days $Days --site-url $SiteUrl
  if ($LASTEXITCODE -ne 0) { throw "build_year.py failed" }
}

Write-Host "Deploying public/ to Cloudflare Pages project '$ProjectName'..."
npx wrangler pages deploy "$root\public" --project-name $ProjectName --commit-dirty=true
if ($LASTEXITCODE -ne 0) { throw "Pages deploy failed" }

Set-Location "$root\deploy\cloudflare"
Write-Host "Deploying the cron Worker..."
npx wrangler deploy --var "SITE_URL:$SiteUrl"
if ($LASTEXITCODE -ne 0) { throw "Worker deploy failed" }

Write-Host ""
Write-Host "Done."
Write-Host "Pages URL: $SiteUrl"
Write-Host "If you have not set the ServerChan secret yet, run:"
Write-Host "  cd deploy/cloudflare"
Write-Host "  npx wrangler secret put SERVERCHAN_SENDKEY"
Write-Host "The Worker cron is 0 0 * * * UTC = 08:00 Asia/Shanghai."
