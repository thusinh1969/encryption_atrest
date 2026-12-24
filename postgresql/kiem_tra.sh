#!/usr/bin/env bash
# Chạy trọn một notebook bản PostgreSQL, không cần trình duyệt.
# Run a whole PostgreSQL lesson notebook from top to bottom, without a browser.
#   bash kiem_tra.sh en   -> Workshop_PostgreSQL_en.ipynb -> Workshop_PostgreSQL_DaChay_en.ipynb
#   bash kiem_tra.sh vi   -> Workshop_PostgreSQL_vi.ipynb -> Workshop_PostgreSQL_DaChay_vi.ipynb
# Không ghi ngôn ngữ: theo ngôn ngữ hệ thống (LANG, bắt đầu bằng vi -> vi, còn lại -> en).
set -euo pipefail
. "$(dirname "$0")/_python.sh"
lang="${1:-${LAB_LANG:-}}"
if [ "$lang" = "vi" ] || [ "$lang" = "en" ]; then
  if [ $# -gt 0 ]; then shift; fi
else
  case "${LANG:-}" in vi*) lang=vi ;; *) lang=en ;; esac
fi
src="Workshop_PostgreSQL_${lang}.ipynb"
out="Workshop_PostgreSQL_DaChay_${lang}.ipynb"
"$PY" -m jupyter nbconvert --to notebook --execute "../notebooks/$src" --output-dir ../notebooks --output "$out" --ExecutePreprocessor.timeout=180
echo
echo "ĐẠT / PASS: every cell ran as expected. Results are in notebooks/$out"
