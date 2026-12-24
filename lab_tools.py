"""
Đồ nghề của lớp học. File này CHỈ lo mấy việc lặt vặt:
bật / tắt OpenBao, mở database DuckDB, in bảng cho dễ nhìn.

Toàn bộ phần "khóa và mở dữ liệu" KHÔNG nằm ở đây. Phần đó bạn tự gõ trong notebook,
vì đó mới là thứ cần hiểu và nhớ.

Dùng từ Terminal:
    python lab_tools.py start     # bật OpenBao mới tinh
    python lab_tools.py stop      # tắt OpenBao
    python lab_tools.py status    # xem đang chạy hay không
    python lab_tools.py reset     # OpenBao mới tinh + xóa database của bài
    python lab_tools.py check     # kiểm tra đồ nghề

Chỉ dùng cho máy học, dữ liệu giả. Không dùng kiểu chạy này cho hệ thống thật.
"""
import os
import shutil
import signal
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

THU_MUC = Path(__file__).resolve().parent
THU_MUC_TAM = THU_MUC / ".lab"                     # nơi để nhật ký OpenBao và file database của bài
TEP_DATABASE = THU_MUC_TAM / "nha_thuoc.duckdb"    # cả database DuckDB nằm gọn trong một file này

# Địa chỉ OpenBao của lớp học. Dùng cổng 8211 để không đụng OpenBao khác (thường ở cổng 8200).
DIA_CHI_OPENBAO = "http://" + os.environ.get("LAB_OPENBAO", "127.0.0.1:8211")

# Thẻ quản trị: thẻ làm được MỌI việc trong OpenBao của lớp học.
# Ở lớp ta tự đặt sẵn cho dễ. Hệ thống thật không bao giờ đặt sẵn và không bao giờ viết thẻ vào code.
THE_QUAN_TRI = "the-quan-tri-chi-dung-trong-lop"

_TEP_SO_HIEU = THU_MUC_TAM / "bao.pid"
_db_dang_mo = None


# ----------------------------------------------------------------------------- OpenBao

def tim_chuong_trinh_bao():
    """Tìm chương trình bao: biến LAB_BAO, rồi .bin/bao cạnh file này, rồi bao có sẵn trên máy."""
    ung_vien = [os.environ.get("LAB_BAO"), str(THU_MUC / ".bin" / "bao"), shutil.which("bao")]
    for duong_dan in ung_vien:
        if duong_dan and Path(duong_dan).is_file():
            return duong_dan
    raise FileNotFoundError("Chưa thấy chương trình bao. Hãy chạy: bash install.sh")


def openbao_dang_chay():
    """Trả về True nếu OpenBao của lớp học đang trả lời."""
    import requests
    try:
        phien = requests.Session()
        phien.trust_env = False                     # gọi thẳng vào máy mình, không đi vòng qua proxy
        return phien.get(DIA_CHI_OPENBAO + "/v1/sys/health", timeout=2).status_code == 200
    except requests.RequestException:
        return False


def _lenh_cua_tien_trinh(so_hieu):
    """Dòng lệnh của tiến trình mang số hiệu này; chuỗi rỗng nếu nó không còn chạy."""
    ket_qua = subprocess.run(["ps", "-p", str(so_hieu), "-o", "stat=,command="],
                             capture_output=True, text=True)
    dong = ket_qua.stdout.strip()
    if not dong or dong.startswith("Z"):            # Z = đã tắt, chỉ còn chờ dọn
        return ""
    return dong


def _cong_dang_bi_chiem():
    import socket
    may, cong = DIA_CHI_OPENBAO[len("http://"):].rsplit(":", 1)
    with socket.socket() as o:
        o.settimeout(1)
        return o.connect_ex((may, int(cong))) == 0


def tat_openbao(im_lang=False):
    """Tắt OpenBao của lớp học. Mọi thứ nó đang giữ (kể cả chìa tổng) biến mất theo."""
    if not _TEP_SO_HIEU.exists():
        if not im_lang:
            print("OpenBao của lớp học không chạy, không có gì để tắt.")
        return
    so_hieu = int(_TEP_SO_HIEU.read_text().strip())
    _TEP_SO_HIEU.unlink()
    if "bao" in _lenh_cua_tien_trinh(so_hieu):      # chỉ tắt nếu đúng là chương trình bao
        os.kill(so_hieu, signal.SIGTERM)
        for _ in range(80):                         # chờ tối đa 8 giây
            try:
                os.waitpid(so_hieu, os.WNOHANG)     # dọn nếu nó do chính phiên Python này bật
            except ChildProcessError:
                pass
            if not _lenh_cua_tien_trinh(so_hieu):
                break
            time.sleep(0.1)
        else:
            os.kill(so_hieu, signal.SIGKILL)
    print("Đã tắt OpenBao của lớp học.")


def bat_openbao():
    """
    Bật một OpenBao MỚI TINH, trống trơn. Nếu đang có cái cũ thì tắt cái cũ trước.

    OpenBao chạy ở "chế độ học" (-dev): giữ mọi thứ trong bộ nhớ, tắt là mất sạch.
    Vì vậy gọi lại hàm này chính là cách "làm lại OpenBao từ đầu".
    """
    chuong_trinh = tim_chuong_trinh_bao()
    tat_openbao(im_lang=True)
    if _cong_dang_bi_chiem():
        raise RuntimeError(f"Có chương trình khác đang chiếm {DIA_CHI_OPENBAO}. Hãy tắt nó, "
                           "hoặc đổi cổng trước khi chạy: export LAB_OPENBAO=127.0.0.1:8222")
    THU_MUC_TAM.mkdir(exist_ok=True)
    nhat_ky = open(THU_MUC_TAM / "openbao.log", "w")
    tien_trinh = subprocess.Popen(
        [chuong_trinh, "server", "-dev",
         "-dev-root-token-id=" + THE_QUAN_TRI,                        # đặt sẵn thẻ quản trị
         "-dev-listen-address=" + DIA_CHI_OPENBAO[len("http://"):],
         "-dev-no-store-token"],                                      # không ghi thẻ ra thư mục nhà
        stdin=subprocess.DEVNULL, stdout=nhat_ky, stderr=subprocess.STDOUT, start_new_session=True)
    _TEP_SO_HIEU.write_text(str(tien_trinh.pid))
    for _ in range(150):                                              # chờ tối đa 30 giây
        if openbao_dang_chay():
            print("OpenBao mới tinh đang chạy tại", DIA_CHI_OPENBAO)
            return
        if tien_trinh.poll() is not None:
            break
        time.sleep(0.2)
    _TEP_SO_HIEU.unlink(missing_ok=True)
    raise RuntimeError("OpenBao không khởi động được. Xem lý do trong file .lab/openbao.log")


# ----------------------------------------------------------------------------- DuckDB

def mo_database_moi():
    """
    Xóa file database cũ của bài (nếu có) rồi mở một database DuckDB mới, trống trơn.
    Trả về đường nối để đọc ghi. Đây là cách "làm lại database từ đầu".
    """
    import duckdb
    global _db_dang_mo
    if _db_dang_mo is not None:
        try:
            _db_dang_mo.close()
        except Exception:
            pass
    THU_MUC_TAM.mkdir(exist_ok=True)
    for tep in THU_MUC_TAM.glob("*.duckdb*"):        # file database, file phụ của nó, và bản sao bị "trộm"
        tep.unlink()
    _db_dang_mo = duckdb.connect(str(TEP_DATABASE))
    print("Database mới, trống trơn:", TEP_DATABASE.relative_to(THU_MUC))
    return _db_dang_mo


@contextmanager
def giao_dich(db):
    """
    Gom nhiều lệnh ghi thành MỘT khối: hoặc tất cả cùng được ghi, hoặc không lệnh nào được ghi.
    Dùng:   with giao_dich(db):
                db.execute(...)
                db.execute(...)
    """
    db.execute("BEGIN")
    try:
        yield
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise


def _rut_gon(gia_tri, toi_da=28):
    if isinstance(gia_tri, (bytes, bytearray, memoryview)):
        gia_tri = bytes(gia_tri)
        chu = gia_tri.hex()
        return chu if len(chu) <= toi_da else f"{chu[:toi_da]}… ({len(gia_tri)} byte)"
    chu = str(gia_tri)
    return chu if len(chu) <= toi_da + 8 else chu[:toi_da + 8] + "…"


def xem_bang(db, cau_hoi, tham_so=None):
    """Chạy một câu SELECT rồi in kết quả thành bảng. Dãy byte dài được in rút gọn."""
    ket_qua = db.execute(cau_hoi, tham_so or [])
    ten_cot = [cot[0] for cot in ket_qua.description]
    cac_dong = [[_rut_gon(o) for o in dong] for dong in ket_qua.fetchall()]
    rong = [max(len(str(x)) for x in cot) for cot in zip(ten_cot, *cac_dong)]
    print(" | ".join(t.ljust(r) for t, r in zip(ten_cot, rong)))
    print("-+-".join("-" * r for r in rong))
    for dong in cac_dong:
        print(" | ".join(o.ljust(r) for o, r in zip(dong, rong)))
    print(f"({len(cac_dong)} dòng)")


# ----------------------------------------------------------------------------- kiểm tra đồ nghề

def kiem_tra_do_nghe():
    """Kiểm tra máy đã đủ đồ: chương trình bao và ba thư viện Python."""
    du = True
    try:
        chuong_trinh = tim_chuong_trinh_bao()
        phien_ban = subprocess.run([chuong_trinh, "version"], capture_output=True, text=True).stdout.strip()
        print("✅ Chương trình OpenBao :", phien_ban or chuong_trinh)
    except (FileNotFoundError, OSError) as loi:
        du = False
        print("❌", loi)
    for ten in ("duckdb", "cryptography", "requests"):
        try:
            thu_vien = __import__(ten)
            print(f"✅ Thư viện {ten:13}: {thu_vien.__version__}")
        except ImportError:
            du = False
            print(f"❌ Thiếu thư viện {ten}. Chạy: bash install.sh")
    print("\nĐủ đồ nghề, bắt đầu được rồi." if du else "\nCòn thiếu, hãy sửa các dòng ❌ trước khi đi tiếp.")
    return du


if __name__ == "__main__":
    viec = sys.argv[1] if len(sys.argv) > 1 else ""
    if viec == "start":
        bat_openbao()
        print("Thẻ quản trị:", THE_QUAN_TRI)
        print("Nhật ký     :", THU_MUC_TAM / "openbao.log")
    elif viec == "stop":
        tat_openbao()
    elif viec == "status":
        print("OpenBao của lớp học ĐANG CHẠY tại" if openbao_dang_chay() else "OpenBao của lớp học KHÔNG chạy tại",
              DIA_CHI_OPENBAO)
    elif viec == "reset":
        bat_openbao()
        for tep in THU_MUC_TAM.glob("*.duckdb*"):
            tep.unlink()
        print("Đã xóa database của bài. Nếu notebook đang mở: chạy lại từ ô 0.2.")
    elif viec == "check":
        sys.exit(0 if kiem_tra_do_nghe() else 1)
    else:
        print(__doc__)
        sys.exit(2)
