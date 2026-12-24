#!/usr/bin/env bash
# Mở notebook bản PostgreSQL trong trình duyệt. / Open a PostgreSQL lesson notebook in the browser.
#   bash teach.sh en   -> Workshop_PostgreSQL_en.ipynb   (English)
#   bash teach.sh vi   -> Workshop_PostgreSQL_vi.ipynb   (Tiếng Việt)
# Không ghi ngôn ngữ: theo ngôn ngữ hệ thống (LANG, bắt đầu bằng vi -> vi, còn lại -> en).
set -euo pipefail
. "$(dirname "$0")/_python.sh"
lang="${1:-${LAB_LANG:-}}"
if [ "$lang" = "vi" ] || [ "$lang" = "en" ]; then
  if [ $# -gt 0 ]; then shift; fi
else
  case "${LANG:-}" in vi*) lang=vi ;; *) lang=en ;; esac
fi
them=()
if [ "$(id -u)" = "0" ]; then them+=(--allow-root); fi
exec "$PY" -m jupyter lab --ip=127.0.0.1 ${them[@]+"${them[@]}"} "$@" "../notebooks/Workshop_PostgreSQL_${lang}.ipynb"
