#!/usr/bin/env bash
# Mở notebook của bài học trong trình duyệt. / Open a lesson notebook in the browser.
#   bash teach.sh en   -> Workshop_en.ipynb   (English)
#   bash teach.sh vi   -> Workshop_vi.ipynb   (Tiếng Việt)
# Không ghi ngôn ngữ: theo ngôn ngữ hệ thống (LANG, bắt đầu bằng vi -> vi, còn lại -> en).
# Chạy trên máy ở xa (không có màn hình):  bash teach.sh en --no-browser
set -euo pipefail
cd "$(dirname "$0")"
. ./_python.sh
lang="${1:-${LAB_LANG:-}}"
if [ "$lang" = "vi" ] || [ "$lang" = "en" ]; then
  if [ $# -gt 0 ]; then shift; fi
else
  case "${LANG:-}" in vi*) lang=vi ;; *) lang=en ;; esac
fi
them=()
if [ "$(id -u)" = "0" ]; then them+=(--allow-root); fi
exec "$PY" -m jupyter lab --ip=127.0.0.1 ${them[@]+"${them[@]}"} "$@" "notebooks/Workshop_${lang}.ipynb"
