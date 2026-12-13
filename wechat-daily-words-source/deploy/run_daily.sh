#!/usr/bin/env bash
# Linux / macOS runner.  Add to crontab:
#   0 8 * * * cd /opt/wechat-daily-words && ./deploy/run_daily.sh >> /var/log/morning-words.log 2>&1
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

export PYTHONIOENCODING=utf-8
PYTHON="${PYTHON:-python3}"

"$PYTHON" scripts/build.py
"$PYTHON" scripts/push.py

if [ -d .git ] && command -v git >/dev/null 2>&1; then
  git add public data/today.json data/archive
  if ! git diff --cached --quiet; then
    git commit -m "chore: daily words $(date +%F)"
    git push
  fi
fi
