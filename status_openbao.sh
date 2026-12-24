#!/usr/bin/env bash
# Xem OpenBao của bài học đang chạy hay không.
set -euo pipefail
cd "$(dirname "$0")"
. ./_python.sh
"$PY" lab_tools.py status
