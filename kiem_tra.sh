#!/usr/bin/env bash
# Chạy trọn một notebook từ đầu đến cuối, không cần trình duyệt.
# Run a whole lesson notebook from top to bottom, without a browser.
#   bash kiem_tra.sh en   -> Workshop_en.ipynb  -> Workshop_DaChay_en.ipynb
#   bash kiem_tra.sh vi   -> Workshop_vi.ipynb  -> Workshop_DaChay_vi.ipynb
# Không ghi ngôn ngữ: theo ngôn ngữ hệ thống (LANG, bắt đầu bằng vi -> vi, còn lại -> en).
set -euo pipefail
cd "$(dirname "$0")"
. ./_python.sh
lang="${1:-${LAB_LANG:-}}"
if [ "$lang" = "vi" ] || [ "$lang" = "en" ]; then
  if [ $# -gt 0 ]; then shift; fi
else
  case "${LANG:-}" in vi*) lang=vi ;; *) lang=en ;; esac
fi
mkdir -p .lab
src="Workshop_${lang}.ipynb"
out="Workshop_DaChay_${lang}.ipynb"
"$PY" -m jupyter nbconvert --to notebook --execute "notebooks/$src" --output-dir notebooks --output "$out" --ExecutePreprocessor.timeout=180
echo
echo "ĐẠT / PASS: every cell ran as expected. Results are in notebooks/$out"
