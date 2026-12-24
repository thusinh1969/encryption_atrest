# Chọn Python cho các script của bài. KHÔNG chạy trực tiếp file này.
# Ưu tiên: biến PYTHON do bạn đặt -> .venv của bài (nếu install.sh đã phải tạo) -> python3 -> python đang dùng.
if [ -n "${PYTHON:-}" ]; then PY="$PYTHON"
elif [ -x ".venv/bin/python" ]; then PY=".venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then PY="python3"
elif command -v python >/dev/null 2>&1; then PY="python"
else echo "Không tìm thấy Python. Hãy cài Python 3.9 trở lên."; exit 1
fi
