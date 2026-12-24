#!/usr/bin/env bash
# Bật một OpenBao MỚI TINH cho bài học (nếu đang có cái cũ thì tắt trước).
set -euo pipefail
cd "$(dirname "$0")"
. ./_python.sh
"$PY" lab_tools.py start
