#!/usr/bin/env bash
# Làm lại từ đầu: OpenBao mới tinh + xóa database của bài.
set -euo pipefail
cd "$(dirname "$0")"
. ./_python.sh
"$PY" lab_tools.py reset
