"""Tải chương trình OpenBao 2.7.4 về thư mục .bin của bài học. Không cài vào hệ thống, không cần sudo."""
import hashlib
import io
import os
import platform
import subprocess
import sys
import tarfile
from pathlib import Path

import requests

PHIEN_BAN = "2.7.4"
# Mã kiểm tra SHA-256 chép từ file checksums.txt của bản phát hành chính thức v2.7.4.
MA_KIEM_TRA = {
    "linux_amd64":  "07da74902ea02b35acf06dd5e446e02fd8dd982f82ca06a0ae6c4e27a38d0cd4",
    "linux_arm64":  "983ce6e4c9bc431d2f8767f72286bb4989859c3526ecc30c529d2c36a7c098b8",
    "darwin_amd64": "e2a123f91a24b9c068ad5709c3fc5f81b716190a7129b7ec3497a55fc746115e",
    "darwin_arm64": "b6eeaff4e61f884b497ce7eaf5324e9689747b93f5138dac9f53fdc915859791",
}

thu_muc = Path(__file__).resolve().parent
dich = thu_muc / ".bin" / "bao"


def chay_duoc(duong_dan):
    try:
        return subprocess.run([str(duong_dan), "version"], capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


if chay_duoc(dich):
    print("Đã có sẵn:", chay_duoc(dich))
    sys.exit(0)

he = platform.system().lower()
may = {"x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64"}.get(platform.machine().lower())
nen_tang = f"{he}_{may}"
if nen_tang not in MA_KIEM_TRA:
    sys.exit(f"Bài này hỗ trợ Linux và macOS (amd64, arm64). Máy bạn là {platform.system()} {platform.machine()}.\n"
             "Trên Windows hãy dùng WSL. Hoặc tự cài OpenBao rồi đặt biến LAB_BAO trỏ tới chương trình bao.")

dia_chi = f"https://github.com/openbao/openbao/releases/download/v{PHIEN_BAN}/openbao_{PHIEN_BAN}_{nen_tang}.tar.gz"
print("Đang tải", dia_chi, "(khoảng 75 MB)…")
try:
    tra_loi = requests.get(dia_chi, timeout=(15, 600))
    tra_loi.raise_for_status()
except requests.RequestException as loi:
    sys.exit(f"Không tải được OpenBao: {loi}\n"
             "Kiểm tra mạng rồi chạy lại. Hoặc tự tải file trên, giải nén lấy file 'bao', đặt vào .bin/bao")
du_lieu = tra_loi.content

ma = hashlib.sha256(du_lieu).hexdigest()
if ma != MA_KIEM_TRA[nen_tang]:
    sys.exit(f"File tải về không khớp mã kiểm tra (được {ma}). Không dùng file này. Hãy chạy lại.")

with tarfile.open(fileobj=io.BytesIO(du_lieu), mode="r:gz") as goi:
    noi_dung = goi.extractfile("bao").read()
dich.parent.mkdir(exist_ok=True)
dich.write_bytes(noi_dung)
os.chmod(dich, 0o755)

phien_ban = chay_duoc(dich)
if not phien_ban:
    sys.exit("Đã tải xong nhưng không chạy được .bin/bao trên máy này.")
print("Đã cài:", phien_ban)
