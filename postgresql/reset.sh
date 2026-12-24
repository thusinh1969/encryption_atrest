#!/usr/bin/env bash
# Làm lại từ đầu: OpenBao mới tinh + xóa hai bảng của bài trong PostgreSQL.
set -euo pipefail
. "$(dirname "$0")/_python.sh"
"$PY" lab_tools_pg.py reset
