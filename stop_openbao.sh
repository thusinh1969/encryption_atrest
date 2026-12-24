#!/usr/bin/env bash
# Tắt OpenBao của bài học. Chìa tổng và mọi thẻ biến mất theo.
set -euo pipefail
cd "$(dirname "$0")"
. ./_python.sh
"$PY" lab_tools.py stop
