#!/usr/bin/env bash
# 跑這個專案的測試。foreman 跑檢查那格也叫這支（它用三個環境變數跟這支講話，見 scripts/check.py 開頭）。
# 做到好驗收乙 1225t
set -euo pipefail
cd "$(dirname "$0")/.."
exec python3 scripts/check.py
