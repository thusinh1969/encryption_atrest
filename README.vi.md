<div align="center">

# 🔐 Ai mở được hồ sơ của An?

**Bài thực hành (tutorial) envelope encryption — DEK/KEK là gì, mã hóa dữ liệu lưu trữ (encryption at rest):**
**AES-GCM, luân chuyển khóa (key rotation) và quản lý khóa với OpenBao (bản fork mã nguồn mở của Vault), Python, DuckDB và PostgreSQL.**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![OpenBao](https://img.shields.io/badge/OpenBao-2.7.4-FFB000)](https://openbao.org/)
[![DuckDB](https://img.shields.io/badge/DuckDB-database%20m%E1%BB%99t%20file-FFF000?logo=duckdb&logoColor=black)](https://duckdb.org/)
[![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04-E95420?logo=ubuntu&logoColor=white)](https://ubuntu.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[English](README.md) · **Tiếng Việt**

</div>

---

## Vì sao repo này tồn tại

An ninh dữ liệu chưa bao giờ khó như bây giờ. Dữ liệu không còn nằm sau một cánh cửa khóa chặt: nó ở trên máy chủ, laptop, lưu trữ đám mây, trong bản sao lưu và ảnh chụp nhanh, trong các file xuất ra và cả dịch vụ bên thứ ba. Một bản sao có thể lọt ra ngoài qua một ổ đĩa bị trộm, một kho lưu trữ cấu hình nhầm, một tài khoản có quyền quá rộng, một nhà cung cấp, hay chỉ một dòng code. Không bức tường nào chặn được tất cả, và quy định pháp lý không bảo vệ được một bản sao đã bị mang đi. Mỗi nhóm phải tự bảo vệ dữ liệu mình giữ — ở mọi nơi dữ liệu đi qua.

Trong những database ấy, dữ liệu người dùng cá nhân là thứ có giá trị nhất và cũng gây thiệt hại nặng nhất khi bị lộ: họ tên, số giấy tờ, địa chỉ, hồ sơ sức khỏe, đơn hàng, kết quả xét nghiệm. Khi một database như thế bị chép đi, **mã hóa mạnh dữ liệu đang lưu (encryption at rest) là lớp phòng thủ cuối cùng nằm trong tay bạn**. Nó biến bản sao bị trộm thành một mớ ký tự vô nghĩa — nhưng chỉ khi chìa khóa được xử lý cẩn thận không kém dữ liệu: cất tách khỏi dữ liệu, được bọc trước khi lưu, không bao giờ xuất ra ngoài, mỗi khách một chìa riêng, đổi chìa khi cần, và không nằm trong tay người không được phép.

Đó chính là điều repo này dạy. Phần lớn tài liệu về chủ đề này dừng ở lý thuyết hoặc gắn với đám mây của một nhà cung cấp. Đây là một bài thực hành miễn phí, không phụ thuộc nhà cung cấp: bạn tự dựng toàn bộ cơ chế bằng Python, để OpenBao giữ chìa khóa, lưu dữ liệu vào DuckDB (hoặc PostgreSQL), rồi tự tay thử phá sản phẩm của chính mình — chép database, sửa một byte, tráo hai hồ sơ, lấy trộm thẻ ra vào, đổi chìa tổng, và cố tình làm mất nó.

**Repo này là gì**

- Một bài thực hành trọn vẹn, chạy được ngay, về mã hóa dữ liệu đang lưu theo mô hình hai lớp chìa (envelope encryption): 9 cụm, 48 ô code, 68 phép kiểm có sẵn.
- Miễn phí, tự chứa, an toàn để nghịch: chạy trên một laptop, không cần tài khoản cloud, không cần biết trước về bảo mật; riêng bài học không cần `sudo`; toàn bộ dữ liệu là giả.
- Tài liệu bằng tiếng Anh và tiếng Việt. Phần chữ trong notebook là tiếng Việt (README tiếng Anh là cửa vào cho người đọc tiếng Anh). Bản chính dùng DuckDB; bản tùy chọn [`postgresql/`](postgresql/) chạy cùng bài học đó trên PostgreSQL.

**Dành cho ai**

Lập trình viên, kỹ sư backend và database, kỹ sư DevSecOps và an ninh thông tin, sinh viên và giảng viên — bất kỳ ai đang giữ dữ liệu của người khác và muốn bảo vệ nó, và muốn chứng minh nó được bảo vệ chứ không chỉ tin là như vậy.

Hết bài, bạn sẽ tự trả lời được câu hỏi quan trọng nhất — nếu ai đó chép database này, họ có đọc được hồ sơ người dùng của bạn không? — bằng một chữ **không** chắc chắn, và giải thích chính xác vì sao, giới hạn nằm ở đâu, và một hệ thống thật cần thêm những gì ngoài bài học này.

## Một câu hỏi duy nhất

Bạn viết phần mềm cho một nhà thuốc. Trong database có tên khách, ngày sinh, đơn hàng, kết quả xét nghiệm.
Một ngày nào đó sẽ có người chép được cả database ấy. Chuyện này xảy ra với công ty ở mọi quy mô.

> **Kẻ trộm đã chép hết database. Họ có đọc được hồ sơ của An không?**

Bài học này giúp bạn tự trả lời câu hỏi đó: tự tay dựng lớp bảo vệ từng bước một, rồi tự tay thử phá nó.

Không cần biết trước gì về bảo mật. Đọc được Python cơ bản là học được.

## Ý tưởng trong một phút

Hình dung một dãy tủ hồ sơ.

- Mỗi khách có **một cái tủ riêng** và **một chiếc chìa riêng** cho tủ đó. Ta gọi là **chìa hồ sơ**.
- Chìa hồ sơ không bao giờ để lung tung. Nó được bỏ vào **phong bì dán kín**, và phong bì để ngay cạnh tủ.
- Chỉ có **một chiếc chìa tổng** mở được các phong bì. Chìa tổng nằm trong **két sắt** và không bao giờ rời khỏi đó. Két sắt ấy là **OpenBao**.

```mermaid
flowchart LR
    A["Hồ sơ của An"] -- "khóa bằng chìa hồ sơ của An" --> B["Hồ sơ đã khóa"]
    C["Chìa hồ sơ của An"] -- "OpenBao dán kín bằng chìa tổng" --> D["Phong bì dán kín"]
    B --> E[("Database")]
    D --> E
    F["Chìa tổng"] -.- G["luôn nằm trong OpenBao"]
```

Kẻ trộm chép database thì lấy được tủ đã khóa và phong bì đã dán. Không có chìa tổng, họ không bóc được phong bì, nên không có chìa hồ sơ, nên không mở được tủ.

Toàn bộ ý tưởng chỉ có vậy. Phần còn lại của bài là làm thật, và kiểm tra xem nó có đứng vững không.

<details>
<summary><b>Tên bạn sẽ gặp trong sách và tài liệu khác</b></summary>

| Trong bài gọi là | Tên thường gặp |
|---|---|
| Chìa hồ sơ | DEK, data encryption key |
| Chìa tổng | KEK, key encryption key |
| Phong bì dán kín | Wrapped DEK |
| Cả mô hình hai lớp chìa | Envelope encryption |
| Dữ liệu được bảo vệ khi nằm trên đĩa | Encryption at rest |

Bài cố ý dùng tên đời thường. Tên thường gặp được gom lại ở phần cuối notebook, sau khi bạn đã hiểu từng thứ là gì.

</details>

## Bạn sẽ làm gì

Bài học là một notebook Jupyter, chia thành 9 cụm. Có hai bản hoàn chỉnh, cùng nằm trong [`notebooks/`](notebooks/):

| Notebook | Ngôn ngữ | Tên trong code |
|---|---|---|
| [`notebooks/Workshop_vi.ipynb`](notebooks/Workshop_vi.ipynb) | Tiếng Việt | Tên tiếng Việt (`khoa`, `mo`, `boc_chia`…) |
| [`notebooks/Workshop_en.ipynb`](notebooks/Workshop_en.ipynb) | English | Tên tiếng Anh (`lock`, `unlock`, `wrap_key`…) |

Hai bản là bản tương ứng chính xác của nhau: cùng 9 cụm, cùng 48 ô code và cùng 68 phép kiểm có sẵn. Chọn bản theo ngôn ngữ bạn thích; các ví dụ dưới đây dùng bản tiếng Việt.

Mỗi ô code là một thử nghiệm nhỏ. Phía trên mỗi ô luôn có: **vì sao làm**, **từng tham số nghĩa là gì**, và **bạn sẽ thấy gì**.

| Cụm | Bạn làm gì | Câu hỏi được trả lời |
|:---:|---|---|
| 0 | Kiểm tra đồ nghề, học nút "làm lại từ đầu" | Lỡ làm hỏng thì sao? |
| 1 | Khóa và mở bằng một chiếc chìa, chỉ dùng Python | Khóa dữ liệu thật ra là làm gì? |
| 2 | Tạo chìa tổng trong OpenBao | Cất chìa ở đâu cho an toàn? |
| 3 | Lưu hồ sơ khách vào database | Trong database thật sự có gì? |
| 4 | Phát thẻ ra vào cho từng vai | Ai được nhờ OpenBao làm gì? |
| 5 | Đóng vai kẻ trộm | Chép hết database thì đọc được gì? |
| 6 | Đổi chìa tổng | Có phải khóa lại cả triệu hồ sơ không? |
| 7 | Tắt OpenBao, rồi làm mất chìa tổng | Két sắt hỏng thì chuyện gì xảy ra? |
| 8 | Tự viết lại từ trí nhớ | Mình tự làm được chưa? |

> **Về tên quầy giữ chìa.** Quầy giữ chìa và khóa hộ của OpenBao được bật dưới một cái tên do ta tự đặt: `Tên-Quầy-Tổng` ở bản tiếng Việt, `My-Key-Counter` ở bản tiếng Anh. Tên đó nằm trong biến `TEN_QUAY` (`COUNTER_NAME` ở bản tiếng Anh), và mọi địa chỉ đều do một hàm nhỏ ghép: `duong_dan_quay()` (`counter_path()` ở bản tiếng Anh) — đổi tên ở một chỗ là mọi thứ theo sau. Đó chỉ là cái tên ta gắn lên đường dẫn, không phải từ khóa cố định.

Hết bài, bạn đã tự viết năm hàm ngắn. Đây là hai hàm quan trọng nhất, viết gọn lại một chút:

```python
def khoa(chia, noi_dung, nhan):
    so_mot_lan = os.urandom(12)            # mỗi lần khóa lấy một số ngẫu nhiên mới
    ban_ro = json.dumps(noi_dung).encode() # đổi dữ liệu thành dãy byte
    o_khoa = AESGCM(chia)                  # lắp chìa vào ổ khóa
    return so_mot_lan, o_khoa.encrypt(so_mot_lan, ban_ro, nhan.encode())

def mo(chia, so_mot_lan, ban_khoa, nhan):
    o_khoa = AESGCM(chia)
    return json.loads(o_khoa.decrypt(so_mot_lan, ban_khoa, nhan.encode()))
```

## Từng bước: cài và chạy trên Ubuntu

Không cần biết trước về bảo mật, không cần tài khoản cloud. Mọi thứ chạy ngay trên máy bạn, và toàn bộ dữ liệu là giả.

### Bước 1 — Chuẩn bị Python

Bỏ qua bước này nếu bạn đã có venv hoặc conda của riêng mình.

```bash
sudo apt update && sudo apt install -y python3 python3-venv git
```

### Bước 2 — Lấy bài học về

```bash
git clone https://github.com/thusinh1969/encryption_atrest.git
cd encryption_atrest
```

### Bước 3 — Cài đồ nghề

```bash
bash install.sh
```

Lệnh này cài 5 thư viện Python và tải OpenBao 2.7.4 (khoảng 75 MB) về `.bin/` trong thư mục này, có đối chiếu với mã kiểm tra do OpenBao công bố.

- Cài vào chính Python bạn đang dùng. Nếu Python đó từ chối (Python hệ thống của Ubuntu là vậy), nó tạo một `.venv` riêng trong thư mục này và dùng `.venv` đó.
- Không dùng `sudo`, không cài máy chủ database, không thay đổi gì bên ngoài thư mục này.

### Bước 4 — Chạy tự kiểm tra

```bash
bash kiem_tra.sh vi     # bản tiếng Việt (Workshop_vi.ipynb)
# hoặc
bash kiem_tra.sh en     # bản tiếng Anh (Workshop_en.ipynb)
```

Script chạy trọn từng ô của notebook đã chọn mà không cần trình duyệt. Chạy xong, nó in `ĐẠT / PASS` và ghi kết quả vào `notebooks/Workshop_DaChay_vi.ipynb` (hoặc `notebooks/Workshop_DaChay_en.ipynb`).

### Bước 5 — Mở notebook và học

```bash
bash teach.sh vi        # bản tiếng Việt
# hoặc
bash teach.sh en        # bản tiếng Anh
```

JupyterLab mở trong trình duyệt với notebook. Bấm `Shift + Enter` ở từng ô, từ trên xuống.

**Cách học:**

1. Đọc đoạn chữ ngắn phía trên ô trước: **vì sao làm**, **trong ô có gì**, **kỳ vọng**.
2. Chạy ô bằng `Shift + Enter`.
3. Tìm dòng `✅ Đúng kỳ vọng` (bản tiếng Anh: `✅ As expected`). Nếu thấy `Khác kỳ vọng`, chạy ô **0.2** rồi làm lại từ cụm 2 — không có gì hỏng cả.
4. Học xong, chạy **ô cuối cùng** để tắt OpenBao.
5. Có thể làm lại từ đầu bất cứ lúc nào (xem bên dưới). Mọi dữ liệu đều là giả.

> **Chọn ngôn ngữ.** Nếu không ghi `vi` / `en`, script theo ngôn ngữ hệ thống (`LANG`): `vi*` mở bản tiếng Việt, còn lại mở bản tiếng Anh. Có thể đặt `LAB_LANG=vi` hoặc `LAB_LANG=en`.
>
> **Máy không có màn hình / máy ở xa:** chạy `bash teach.sh vi --no-browser` (hoặc `en --no-browser`) rồi mở địa chỉ nó in ra.

## Bật, tắt OpenBao

```bash
bash start_openbao.sh     # bật một OpenBao mới tinh, trống trơn (tắt cái cũ trước nếu có)
bash stop_openbao.sh      # tắt
bash status_openbao.sh    # đang chạy hay không
```

| | |
|---|---|
| Địa chỉ | `http://127.0.0.1:8211` (cố ý không dùng cổng mặc định 8200) |
| Thẻ quản trị của bài | `the-quan-tri-chi-dung-trong-lop` |
| File nhật ký | `.lab/openbao.log` |
| Đổi cổng | `export LAB_OPENBAO=127.0.0.1:8222` |

OpenBao trong bài chạy ở **chế độ học**: giữ mọi thứ trong bộ nhớ. Tắt là mất sạch, nhờ vậy làm lại rất nhanh. Cụm 7 cho thấy vì sao hệ thống thật không bao giờ được chạy kiểu này.

Notebook cũng tự bật được OpenBao, nên không bắt buộc phải chạy `start_openbao.sh` trước.

## Làm lại từ đầu, bất cứ lúc nào

Làm hỏng là một phần của bài học. Mọi dữ liệu đều là giả.

| Bạn muốn | Làm thế này |
|---|---|
| Làm lại ngay trong notebook | Chạy ô **0.2**, rồi đi tiếp từ cụm 2 |
| Làm lại riêng cụm 5, 6 hoặc 7 | Chạy ô đầu tiên của cụm đó |
| Làm lại từ Terminal | `bash reset.sh`, rồi chạy ô 0.2 trong notebook |
| Xóa mọi thứ bài đã tạo | `bash stop_openbao.sh`, rồi xóa thư mục `.lab` |

Cả database là một file trong `.lab/`: `nha_thuoc.duckdb` ở bản tiếng Việt, `pharmacy.duckdb` ở bản tiếng Anh. Làm lại nghĩa là xóa file đó.

## Tùy chọn: bản PostgreSQL

Bài chính lưu dữ liệu bằng DuckDB để không phải cài thêm gì. Cùng bài học đó trên PostgreSQL nằm trong [`postgresql/`](postgresql/), có hướng dẫn ngắn riêng. Bản này cũng có hai ngôn ngữ trong `notebooks/`:

- `notebooks/Workshop_PostgreSQL_vi.ipynb` — Tiếng Việt
- `notebooks/Workshop_PostgreSQL_en.ipynb` — English

Sau khi đã cài bản chính:

```bash
cd postgresql
# chuẩn bị PostgreSQL (Ubuntu, Docker hoặc bản có sẵn) — xem postgresql/README.md
bash install.sh
bash kiem_tra.sh vi     # hoặc: en
bash teach.sh vi        # hoặc: en
```

Đây là phần tùy chọn, bài chính không phụ thuộc vào nó.

## OpenBao có nhanh không, và tốn bao nhiêu tiền?

OpenBao là phần mềm mã nguồn mở, miễn phí (giấy phép Mozilla Public License 2.0, do OpenSSF thuộc Linux Foundation quản lý): không phí bản quyền, không tính tiền theo số lần gọi. Bạn trả tiền cho máy chủ và cho những người giữ chúng luôn chạy và có bản sao lưu. Và trong cách thiết kế mà bài này dạy, OpenBao hiếm khi là chỗ nghẽn: nó được hỏi **một lần cho mỗi khách** để bóc phong bì của khách đó, không phải một lần cho mỗi dòng dữ liệu, nên tải đi theo số khách đang phục vụ còn việc khóa và mở hồ sơ diễn ra ngay trong ứng dụng.

- Đo trên máy 2 nhân CPU với OpenBao 2.7.4: khoảng **8.000 phong bì bóc mỗi giây** khi mỗi lần gọi bóc một phong bì (thời gian chờ thường gặp khoảng 1 phần nghìn giây), và khoảng **250.000 phong bì mỗi giây** khi mỗi lần gọi bóc 200 phong bì.
- Với tốc độ đó, phục vụ 100 triệu khách mỗi ngày (mỗi khách một phong bì) cần trung bình khoảng 1.160 lần gọi mỗi giây — thấp hơn nhiều so với con số đo được.
- Dịch vụ giữ chìa của đám mây thì tính tiền theo số lần gọi: với giá niêm yết 0,03 USD cho 10.000 lần gọi, 100 triệu phong bì mỗi ngày tốn khoảng 9.000 USD một tháng.

Chỉ hai hàm nhỏ (`boc_chia` / `mo_boc`) nói chuyện với dịch vụ giữ chìa, nên có thể thay OpenBao bằng dịch vụ khác nếu cần.

📄 **Chi tiết đầy đủ — số đo, ước lượng với một tỷ khách, và so sánh chi phí, tính năng với AWS KMS, Google Cloud KMS, Azure Key Vault:** [`OpenBao_KMS.md`](OpenBao_KMS.md)

## Trong repo có gì

| Đường dẫn | Để làm gì |
|---|---|
| `notebooks/Workshop_vi.ipynb` | Bài học — bản tiếng Việt (chữ và tên code tiếng Việt) |
| `notebooks/Workshop_en.ipynb` | Bài học — bản tiếng Anh (chữ và tên code tiếng Anh) |
| `notebooks/Workshop_DaChay_vi.ipynb` | Bản tiếng Việt đã chạy sẵn, có kết quả từng ô, để xem trước hoặc đối chiếu |
| `notebooks/Workshop_DaChay_en.ipynb` | Bản tiếng Anh đã chạy sẵn, có kết quả từng ô |
| `notebooks/Workshop_PostgreSQL_vi.ipynb`, `notebooks/Workshop_PostgreSQL_en.ipynb` | Bản PostgreSQL tùy chọn, tiếng Việt và tiếng Anh |
| `notebooks/Workshop_PostgreSQL_DaChay_vi.ipynb`, `notebooks/Workshop_PostgreSQL_DaChay_en.ipynb` | Bản PostgreSQL đã chạy sẵn, có kết quả từng ô |
| `lab_tools.py` | Đồ nghề cho bản tiếng Việt: bật tắt OpenBao, mở database, in bảng. Không chứa phần khóa dữ liệu; phần đó bạn tự viết |
| `lab_tools_en.py` | Đồ nghề tương tự cho bản tiếng Anh |
| `install.sh`, `install_bao.py`, `requirements.txt` | Cài đặt |
| `start_openbao.sh`, `stop_openbao.sh`, `status_openbao.sh` | Điều khiển OpenBao |
| `reset.sh` | Làm lại từ đầu |
| `teach.sh` | Mở notebook: `bash teach.sh vi` hoặc `bash teach.sh en` |
| `kiem_tra.sh` | Chạy trọn notebook không cần trình duyệt: `bash kiem_tra.sh vi` hoặc `bash kiem_tra.sh en` |
| `postgresql/` | Cài đặt, đồ nghề và hướng dẫn cho bản PostgreSQL |
| `OpenBao_KMS.md` | Độ chịu tải, chi phí và so sánh với dịch vụ giữ chìa của đám mây (English + Tiếng Việt) |

## Đã kiểm chứng gì

Trên **Ubuntu 24.04, x86-64, Python 3.13**, với **OpenBao 2.7.4** thật, DuckDB 2.0.1, cryptography 50.0.1 và 51.0.1:

- Giải nén vào thư mục trống, chạy `install.sh` rồi `kiem_tra.sh`: cả 48 ô code chạy hết, 68 phép kiểm có sẵn trong bài đều đạt. Đã lặp lại với Python dùng thẳng, với venv đang bật, và với Python từ chối `pip` (tự tạo `.venv`).
- Các script bật, tắt, xem trạng thái và làm lại: gọi lặp nhiều lần, gọi từ thư mục khác, và khi cổng đã bị chương trình khác chiếm.
- Mọi đường "làm lại từ đầu" trong notebook, kể cả bỏ dở giữa chừng rồi quay lại ở một phiên mới.
- Bản PostgreSQL tùy chọn, trên PostgreSQL 16.16: cùng 48 ô và 68 phép kiểm đều đạt.
- Sau khi sửa cách đặt tên quầy, cả bốn bản (tiếng Việt và tiếng Anh, DuckDB và PostgreSQL) đã được chạy lại trọn vẹn trên Linux x86-64 (Python 3.10, OpenBao 2.7.4 thật, DuckDB 1.5.6, cryptography 43.0.3; PostgreSQL 17.12, psycopg 3.3.10): mỗi bản 48 ô code, 68 phép kiểm đều đạt.

**Chưa kiểm chứng:** Python 3.12 có sẵn của Ubuntu và các bản Python từ 3.9 đến 3.12, macOS, máy ARM64, và việc bấm tay từng ô trong trình duyệt (các ô được chạy bằng `nbconvert`). Nếu máy bạn gặp lỗi, hãy mở một issue kèm mấy dòng cuối mà `install.sh` hoặc `kiem_tra.sh` in ra.

## An toàn

Repo này để học.

- Chỉ dùng dữ liệu giả. Không trỏ bài này vào OpenBao đang phục vụ công việc thật.
- Thẻ quản trị được viết sẵn trong `lab_tools.py` (bản tiếng Việt) và `lab_tools_en.py` (bản tiếng Anh). Việc đó chỉ chấp nhận được trong lớp học.
- Cụm 8 của notebook liệt kê những gì hệ thống thật cần mà bài này không làm: OpenBao lưu xuống đĩa và có sao lưu, đường truyền được mã hóa, thẻ ra vào ngắn hạn không viết trong code, và sổ ghi lại ai đã mở cái gì.

## Đóng góp

Rất hoan nghênh sửa lỗi, viết lại cho dễ hiểu hơn, và bản dịch. Xin giữ hai nguyên tắc của bài: giải thích mỗi từ mới ngay lần đầu nó xuất hiện, và mỗi ô đều nói rõ vì sao có nó và người học sẽ thấy gì.

## Từ khóa

mã hóa dữ liệu lưu trữ · mã hóa dữ liệu at-rest · envelope encryption · DEK · KEK · DEK KEK là gì · AES-GCM · luân chuyển khóa · key rotation · quản lý khóa · OpenBao · Vault · Python · DuckDB · PostgreSQL · Jupyter notebook · bài thực hành · hướng dẫn · tiếng Việt

## Giấy phép

Phát hành theo giấy phép MIT. Xem [`LICENSE`](LICENSE).
