# Dùng đúng Python mà thư mục cha đã chọn. KHÔNG chạy trực tiếp file này.
cd "$(dirname "$0")/.."
. ./_python.sh
case "$PY" in .venv/*) PY="$PWD/$PY" ;; esac
cd postgresql
