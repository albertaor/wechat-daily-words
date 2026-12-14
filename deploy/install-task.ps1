# Register a Windows Scheduled Task that runs every day at 08:00.
# Right-click PowerShell -> "Run as administrator", then:
#   powershell -ExecutionPolicy Bypass -File .\deploy\install-task.ps1
#
# The task uses the current user's interactive session by default, so the PC
# must be on and the user logged in at 08:00.  For a headless server, use the
# Linux cron example in README.md instead.

$ErrorActionPreference = "Stop"
$taskName = "MorningWordsDaily"
$script = Join-Path $PSScriptRoot "run_daily.ps1"

if (-not (Test-Path $script)) {
  throw "找不到 $script"
}

$action = New-ScheduledTaskAction `
  -Execute "powershell.exe" `
  -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$script`"" `
  -WorkingDirectory (Split-Path -Parent $PSScriptRoot)

$trigger = New-ScheduledTaskTrigger -Daily -At "08:00"
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet `
  -StartWhenAvailable `
  -DontStopIfGoingOnBatteries `
  -AllowStartIfOnBatteries `
  -ExecutionTimeLimit (New-TimeSpan -Minutes 20)

Register-ScheduledTask `
  -TaskName $taskName `
  -Action $action `
  -Trigger $trigger `
  -Principal $principal `
  -Settings $settings `
  -Description "每天 08:00 生成并推送晨间十词。" `
  -Force | Out-Null

Write-Host "已创建计划任务：$taskName（每天 08:00）"
Write-Host "手动测试：Start-ScheduledTask -TaskName $taskName"
Write-Host "删除任务：Unregister-ScheduledTask -TaskName $taskName -Confirm:`$false"
