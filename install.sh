#!/usr/bin/env bash
# Cài đồ cho bài học: 5 thư viện Python + chương trình OpenBao (tải về thư mục .bin của bài).
# Dùng chính Python bạn đang dùng (venv, conda... đều được). Không cần sudo.
set -euo pipefail
cd "$(dirname "$0")"
. ./_python.sh

"$PY" -c 'import sys; assert sys.version_info >= (3, 9), "Cần Python 3.9 trở lên, đang có " + sys.version.split()[0]'
echo "== Dùng Python: $("$PY" -c 'import sys; print(sys.executable, sys.version.split()[0])')"

echo "== Cài thư viện Python"
if ! "$PY" -m pip install -r requirements.txt; then
  echo
  echo "== Python này không cho pip cài thẳng vào (thường gặp ở Python hệ thống của Ubuntu)."
  echo "== Tạo môi trường riêng cho bài tại .venv rồi cài vào đó."
  if ! "$PY" -m venv .venv; then
    echo "Không tạo được .venv. Trên Ubuntu hãy chạy:  sudo apt install python3-venv  rồi chạy lại install.sh"
    echo "Hoặc bật môi trường Python của riêng bạn (venv/conda) rồi chạy lại install.sh"
    exit 1
  fi
  PY=".venv/bin/python"
  "$PY" -m pip install -r requirements.txt
fi

echo "== Cài chương trình OpenBao"
"$PY" install_bao.py

echo "== Kiểm tra"
"$PY" lab_tools.py check
echo
echo "Xong. Bước tiếp:  bash kiem_tra.sh   (chạy thử trọn bài)   hoặc   bash teach.sh   (mở notebook)"
