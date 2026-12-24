"""
Đồ nghề cho bản PostgreSQL của bài học (tùy chọn).

Phần bật / tắt OpenBao dùng lại nguyên file lab_tools.py ở thư mục cha.
File này chỉ thêm: nối vào PostgreSQL, xóa hai bảng của bài, in bảng.

Dùng từ Terminal:
    python lab_tools_pg.py check     # kiểm tra đồ nghề
    python lab_tools_pg.py reset     # OpenBao mới tinh + xóa hai bảng của bài
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))      # để dùng được lab_tools.py ở thư mục cha

from lab_tools import (bat_openbao, tat_openbao, openbao_dang_chay, tim_chuong_trinh_bao,   # noqa: E402,F401
                       DIA_CHI_OPENBAO, THE_QUAN_TRI, THU_MUC_TAM)

# Địa chỉ PostgreSQL của bài: người dùng "lab", mật khẩu "lab", database "openbao_lab".
# Dùng PostgreSQL khác:  export LAB_POSTGRES="postgresql://nguoi_dung:mat_khau@dia_chi:cong/ten_database"
DIA_CHI_POSTGRES = os.environ.get("LAB_POSTGRES", "postgresql://lab:lab@127.0.0.1:5432/openbao_lab")


def ket_noi_postgres():
    """Mở một đường nối tới PostgreSQL của bài. Mỗi lệnh ghi có hiệu lực ngay."""
    import psycopg
    try:
        return psycopg.connect(DIA_CHI_POSTGRES, autocommit=True, connect_timeout=5)
    except psycopg.OperationalError as loi:
        raise RuntimeError(
            "Chưa nối được PostgreSQL tại " + DIA_CHI_POSTGRES.split("@")[-1] +
            ". Xem postgresql/README.md, mục 'Chuẩn bị PostgreSQL'.\nLý do máy báo: " + str(loi).strip()) from None


def xoa_bang_postgres(db):
    """Xóa hai bảng của bài học. Không đụng tới bất cứ thứ gì khác trong PostgreSQL."""
    # Xóa luôn bảng của bản tiếng Anh (nếu có), để nút "làm lại từ đầu" luôn sạch.
    for bang in ("ho_so", "records", "khach_hang", "customers"):
        db.execute("DROP TABLE IF EXISTS " + bang)
    print("PostgreSQL: đã xóa hai bảng khach_hang và ho_so (nếu có).")


def _rut_gon(gia_tri, toi_da=28):
    if isinstance(gia_tri, (bytes, bytearray, memoryview)):
        gia_tri = bytes(gia_tri)
        chu = gia_tri.hex()
        return chu if len(chu) <= toi_da else f"{chu[:toi_da]}… ({len(gia_tri)} byte)"
    chu = str(gia_tri)
    return chu if len(chu) <= toi_da + 8 else chu[:toi_da + 8] + "…"


def xem_bang(db, cau_hoi, tham_so=None):
    """Chạy một câu SELECT rồi in kết quả thành bảng. Dãy byte dài được in rút gọn."""
    ket_qua = db.execute(cau_hoi, tham_so)
    ten_cot = [cot.name for cot in ket_qua.description]
    cac_dong = [[_rut_gon(o) for o in dong] for dong in ket_qua.fetchall()]
    rong = [max(len(str(x)) for x in cot) for cot in zip(ten_cot, *cac_dong)]
    print(" | ".join(t.ljust(r) for t, r in zip(ten_cot, rong)))
    print("-+-".join("-" * r for r in rong))
    for dong in cac_dong:
        print(" | ".join(o.ljust(r) for o, r in zip(dong, rong)))
    print(f"({len(cac_dong)} dòng)")


def kiem_tra_do_nghe():
    """Kiểm tra máy đã đủ ba thứ: chương trình bao, PostgreSQL, thư viện."""
    du = True
    try:
        import subprocess
        phien_ban = subprocess.run([tim_chuong_trinh_bao(), "version"], capture_output=True, text=True).stdout.strip()
        print("✅ Chương trình OpenBao :", phien_ban)
    except (FileNotFoundError, OSError):
        du = False
        print("❌ Chưa thấy chương trình bao. Ở thư mục cha hãy chạy: bash install.sh")
    for ten in ("psycopg", "cryptography", "requests"):
        try:
            print(f"✅ Thư viện {ten:13}: {__import__(ten).__version__}")
        except ImportError:
            du = False
            print(f"❌ Thiếu thư viện {ten}. Chạy: bash install.sh (trong thư mục postgresql)")
    if du:
        try:
            db = ket_noi_postgres()
            print("✅ PostgreSQL           :", db.execute("SHOW server_version").fetchone()[0])
            db.close()
        except RuntimeError as loi:
            du = False
            print("❌", loi)
    print("\nĐủ đồ nghề, bắt đầu được rồi." if du else "\nCòn thiếu, hãy sửa các dòng ❌ trước khi đi tiếp.")
    return du


if __name__ == "__main__":
    viec = sys.argv[1] if len(sys.argv) > 1 else ""
    if viec == "check":
        sys.exit(0 if kiem_tra_do_nghe() else 1)
    elif viec == "reset":
        bat_openbao()
        xoa_bang_postgres(ket_noi_postgres())
        print("Nếu notebook đang mở: chạy lại từ ô 0.2.")
    else:
        print(__doc__)
        sys.exit(2)
