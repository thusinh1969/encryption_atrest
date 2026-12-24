# Bản PostgreSQL (tùy chọn) · PostgreSQL edition (optional)

[Tiếng Việt](#tiếng-việt) · [English](#english)

Các notebook của bản này nằm trong [`../notebooks/`](../notebooks/):

- `Workshop_PostgreSQL_vi.ipynb` — Tiếng Việt
- `Workshop_PostgreSQL_en.ipynb` — English
- `Workshop_PostgreSQL_DaChay_vi.ipynb`, `Workshop_PostgreSQL_DaChay_en.ipynb` — bản đã chạy sẵn, có kết quả từng ô

---

## Tiếng Việt

Thư mục này chứa phần cài đặt và đồ nghề cho **cùng bài học đó**, nhưng lưu hồ sơ vào **PostgreSQL** thay cho DuckDB.
Dành cho nhóm muốn tập trên đúng loại database mình dùng hằng ngày. Người mới học nên bắt đầu ở bản chính (thư mục cha), vì không phải cài gì thêm.

Phần OpenBao và phần khóa dữ liệu giống hệt bản chính. Chỉ khác ba chỗ: cách nối database, kiểu cột chứa byte (`BYTEA`), và cách đóng vai kẻ trộm (xuất dữ liệu ra file thay vì chép file database).

### Chuẩn bị PostgreSQL

Bài cần một PostgreSQL có người dùng `lab`, mật khẩu `lab`, database `openbao_lab`. Chọn **một** trong ba cách:

**Cách 1 — Ubuntu, cài thẳng vào máy** (cần sudo):

```bash
bash setup_postgres_ubuntu.sh
```

**Cách 2 — Docker:**

```bash
docker run -d --name lab-postgres -p 127.0.0.1:5432:5432 \
  -e POSTGRES_USER=lab -e POSTGRES_PASSWORD=lab -e POSTGRES_DB=openbao_lab postgres:16
```

**Cách 3 — PostgreSQL bạn đã có sẵn.** Tạo một database trống cho bài, rồi chỉ đường tới nó:

```bash
export LAB_POSTGRES="postgresql://nguoi_dung:mat_khau@dia_chi:cong/ten_database"
```

### Cài và chạy — từng bước

```bash
# 1. Nếu chưa cài bản chính (OpenBao + thư viện Python):
(cd .. && bash install.sh)

# 2. Cài thêm thư viện nối PostgreSQL, rồi kiểm tra:
bash install.sh

# 3. Chạy thử trọn bài không cần trình duyệt; phải in ra ĐẠT / PASS:
bash kiem_tra.sh vi     # hoặc: bash kiem_tra.sh en

# 4. Mở notebook:
bash teach.sh vi        # hoặc: bash teach.sh en
```

Không ghi `vi` / `en`: script theo ngôn ngữ hệ thống (`LANG`; `vi*` → tiếng Việt, còn lại → tiếng Anh).

Trong notebook, bấm `Shift + Enter` từ trên xuống. Học xong, chạy ô cuối cùng để tắt OpenBao. Bật, tắt OpenBao: dùng các script ở thư mục cha (`start_openbao.sh`, `stop_openbao.sh`, `status_openbao.sh`).

### Làm lại từ đầu

| Muốn | Làm |
|---|---|
| Trong notebook | Chạy ô **0.2**, rồi chạy lại từ cụm 2 |
| Từ Terminal | `bash reset.sh` |

Bài chỉ tạo và xóa hai bảng của chính nó (`khach_hang`, `ho_so` ở bản tiếng Việt; `customers`, `records` ở bản tiếng Anh). Không đụng tới bảng nào khác trong database.

### Đã kiểm chứng gì

Trên Ubuntu 24.04 x86-64, Python 3.13, OpenBao 2.7.4 thật, **PostgreSQL 16.16**, psycopg 3.3.10: `install.sh` rồi `kiem_tra.sh` chạy hết 48 ô code, 68 phép kiểm đều đạt; các đường làm lại (ô 0.2 giữa chừng, bỏ dở rồi mở phiên mới, làm lại riêng cụm 6, `reset.sh`) đều chạy.

Cả hai bản PostgreSQL (tiếng Việt và tiếng Anh) đã được chạy lại trọn vẹn sau khi sửa cách đặt tên quầy trên Linux x86-64, Python 3.10, OpenBao 2.7.4 thật, PostgreSQL 17.12 trong Docker, psycopg 3.3.10: mỗi bản 48 ô code, 68 phép kiểm đều đạt.

**Chưa chạy:** `setup_postgres_ubuntu.sh`; lệnh Docker ghi ở trên (bản thử đã chạy PostgreSQL 17 trong Docker với địa chỉ chỉ định qua `LAB_POSTGRES`); các phiên bản PostgreSQL khác 16/17.

---

## English

This folder holds the setup and the helpers for **the same lesson**, storing the records in **PostgreSQL** instead of DuckDB.
It is for teams who want to practise on the kind of database they use every day. First-time learners should start with the main edition in the parent folder, which needs nothing extra.

The notebook editions are in [`../notebooks/`](../notebooks/): `Workshop_PostgreSQL_en.ipynb` (English) and `Workshop_PostgreSQL_vi.ipynb` (Vietnamese). They are exact counterparts of each other.

The OpenBao part and the locking code are identical to the main edition. Only three things differ: how the database is reached, the column type for bytes (`BYTEA`), and how the thief is played (data is exported to a file instead of copying the database file).

### Prepare PostgreSQL

The lesson needs a PostgreSQL with user `lab`, password `lab`, database `openbao_lab`. Pick **one**:

- **Ubuntu, installed on the machine** (needs sudo): `bash setup_postgres_ubuntu.sh`
- **Docker:**

  ```bash
  docker run -d --name lab-postgres -p 127.0.0.1:5432:5432 \
    -e POSTGRES_USER=lab -e POSTGRES_PASSWORD=lab -e POSTGRES_DB=openbao_lab postgres:16
  ```

- **Your own PostgreSQL:** create an empty database for the lesson and set `LAB_POSTGRES` to its address:

  ```bash
  export LAB_POSTGRES="postgresql://user:password@host:port/database_name"
  ```

### Install and run — step by step

```bash
# 1. If the main edition is not installed yet (OpenBao + Python libraries):
(cd .. && bash install.sh)

# 2. Add the PostgreSQL library, then check everything:
bash install.sh

# 3. Run the whole lesson without a browser; it must print ĐẠT / PASS:
bash kiem_tra.sh en     # or: bash kiem_tra.sh vi

# 4. Open the notebook:
bash teach.sh en        # or: bash teach.sh vi
```

If you leave out `en` / `vi`, the scripts follow your system language (`LANG`; `vi*` → Vietnamese, anything else → English).

In the notebook, press `Shift + Enter` from top to bottom. When you finish, run the last cell to stop OpenBao. To start or stop OpenBao, use the scripts in the parent folder (`start_openbao.sh`, `stop_openbao.sh`, `status_openbao.sh`).

### Start over

| You want to | Do this |
|---|---|
| Start over inside the notebook | Run cell **0.2**, then continue from part 2 |
| Start over from the Terminal | `bash reset.sh` |

The lesson only creates and drops its own two tables (`customers`, `records` in the English edition; `khach_hang`, `ho_so` in the Vietnamese edition). It touches nothing else in the database.

### What has been tested

Ubuntu 24.04 x86-64, Python 3.13, real OpenBao 2.7.4, **PostgreSQL 16.16**, psycopg 3.3.10: all 48 code cells run and all 68 checks pass, including every "start over" path.

Both PostgreSQL editions (Vietnamese and English) were re-run end to end after the key-counter naming change on Linux x86-64, Python 3.10, real OpenBao 2.7.4, PostgreSQL 17.12 in Docker, psycopg 3.3.10: all 48 code cells and all 68 checks pass in each.

**Not tested:** `setup_postgres_ubuntu.sh`; the Docker command shown above (the test ran PostgreSQL 17 in Docker at an address set through `LAB_POSTGRES`); PostgreSQL versions other than 16/17.
