#!/usr/bin/env bash
# Cài thêm thư viện nối PostgreSQL và kiểm tra. Chạy sau khi đã chạy install.sh ở thư mục cha.
set -euo pipefail
. "$(dirname "$0")/_python.sh"
if [ ! -x ../.bin/bao ] && ! command -v bao >/dev/null 2>&1; then echo "Hãy chạy install.sh ở thư mục cha trước:  (cd .. && bash install.sh)"; exit 1; fi
"$PY" -m pip install -r requirements.txt
"$PY" lab_tools_pg.py check
echo
echo "Xong. Bước tiếp:  bash kiem_tra.sh   hoặc   bash teach.sh"
