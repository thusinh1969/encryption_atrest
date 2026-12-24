# OpenBao: does it scale, and what does it cost?

### OpenBao có nhanh không, và tốn bao nhiêu tiền?

This page answers two practical questions about OpenBao — and shows how the lesson would look with another key service instead.

**English** · [Tiếng Việt](#vi)

---

<a name="en"></a>

## 🇬🇧 English

1. **Does it scale?** — how much work OpenBao can carry, and why the design in this lesson keeps that work small.
2. **What does it cost?** — what is free, what you still pay for, and how the price compares with the key services of the big clouds.

> **The short answer.** OpenBao is free, open-source software (Mozilla Public License 2.0, under the OpenSSF of the Linux Foundation). There is no licence fee and no fee per request; you pay for the machines and for the people who keep them running and backed up. It is also rarely the limit: the application asks OpenBao **once per customer**, not once per row, so the load follows the number of customers served — not the size of the database.

### 1. Does OpenBao scale?

The reason is the design taught in this lesson more than raw speed:

- OpenBao is asked **once per customer**, to open that customer's sealed envelope. It is **not** asked once per row or once per transaction.
- Locking and unlocking the records themselves happens inside your application, in memory, with the record key.
- So the load on OpenBao follows the number of customers being served, and the size of your database does not matter to it.

#### Measured on a small machine

OpenBao 2.7.4 on a machine with **2 CPU cores**, with the load tool running on the same two cores, in learning mode, no encrypted connection and no access log:

| What OpenBao is asked to do | Result |
|---|---|
| Open one sealed envelope per request | about **8,000 per second**, typical wait about 1 millisecond |
| Seal one record key per request | about **8,000 per second** |
| Open 200 envelopes in one request | about **250,000 envelopes per second** |
| Re-seal 200 envelopes in one request, after a master-key change | about **130,000 envelopes per second** |

A real deployment adds an encrypted connection and an access log and uses separate machines, so expect lower numbers per core — measure on your own hardware. By default OpenBao 2.7.4 also refuses very large requests: a batch of 400 envelopes was accepted and a batch of 500 was refused, so keep batches at a few hundred.

#### What that means for one billion customers

Simple arithmetic from the numbers above. These are estimates to show the order of magnitude, not a promise.

| Situation | Work for OpenBao | Compared with the small machine above |
|---|---|---|
| 100 million customers are served in a day, one envelope opened for each | about 1,160 per second on average | well inside 8,000 per second |
| The same day at a peak 5 times the average | about 5,800 per second | still inside 8,000 per second |
| The application keeps an opened record key in memory for a few minutes | fewer requests still | |
| The master key is replaced and all 1,000,000,000 envelopes are re-sealed | 1 billion ÷ 130,000 per second | about **2 hours** of OpenBao time |

In the last row the slow part is your database writing one billion new envelopes; OpenBao is the quick part. The customer records themselves are never touched — that is the whole point of having two layers of keys.

Three things decide real capacity more than OpenBao's speed: how many OpenBao machines you run so that one failure does not stop the application; how long the application may keep an opened record key in memory; and how fast your database can write.

### 2. What does OpenBao cost?

OpenBao itself is free: released under the Mozilla Public License 2.0 and governed by the Open Source Security Foundation (OpenSSF) of the Linux Foundation. There is no licence fee and no fee per request. ([licence and governance](https://openbao.org/docs/policies/osps-baseline))

"Free" does not mean "no cost": you run the servers yourself, and you are responsible for keeping them available and backed up. Those machines — and the people who look after them — are your cost.

By contrast, cloud key services charge per key and per request. At the list price of **$0.03 per 10,000 requests**:

- opening 100 million envelopes a day is about 3 billion requests a month — about **$9,000 per month**;
- re-sealing one billion envelopes once is about **$3,000**, and at a limit of 10,000 requests per second it takes about 28 hours.

> Prices and limits below were read from the official pages on **24 December 2026**. They change over time — follow the links before deciding.

### 3. Using a different key service instead of OpenBao

The design does not depend on OpenBao. Any service that can **keep a master key inside itself** and **seal and open small pieces of data on request** can take its place. Cloud providers call such a service a **KMS** (key management service — a service that manages keys).

#### What changes in the code, and what does not

| Part of the lesson | Changes? |
|---|---|
| `make_key`, `lock`, `unlock` (make a record key, lock, unlock) | **No.** Pure Python |
| Database tables and all the functions that read and write customer records | **No** |
| `wrap_key`, `unwrap_key` (seal and open an envelope) | **Yes.** These two functions call the key service |
| Replacing the master key and re-sealing envelopes (Part 6) | **Yes** |
| Access cards and permission lists (Part 4) | **Yes.** Each service has its own way of saying who may do what |

So moving to another key service means rewriting two short functions and the permission setup.

#### The same jobs, under each service's own names

| Job in this lesson | OpenBao | AWS KMS | Google Cloud KMS | Azure Key Vault |
|---|---|---|---|---|
| Seal a record key | `encrypt` | `Encrypt` | `encrypt` | `wrapKey` |
| Open an envelope | `decrypt` | `Decrypt` | `decrypt` | `unwrapKey` |
| Replace the master key | `rotate` | key rotation | new key version | new key version |
| Re-seal an envelope with the new master key | `rewrap` | `ReEncrypt` | open, then seal again | open, then seal again |
| Who may do what | policies and tokens | IAM and key policies | IAM | access policies or role assignments |

#### How the choices compare

| | OpenBao (you run it) | AWS KMS | Google Cloud KMS | Azure Key Vault |
|---|---|---|---|---|
| Price for the service | none | $1 per key per month, plus $0.03 per 10,000 requests | $0.06 per software key version per month, plus $0.03 per 10,000 operations | per 10,000 transactions; see the pricing page |
| Default speed limit | whatever your machines can do | 10,000 requests per second in some regions, up to 100,000 in three regions; can be raised | counted in tokens per project since February 2026; see the quota page | 4,000 transactions per 10 seconds per vault for software keys |
| Who keeps the master key | you | the provider | the provider | the provider |
| Who keeps it running | you | the provider | the provider | the provider |
| Works without Internet or outside a cloud | yes | no | no | no |
| Official pages | [docs](https://openbao.org/docs/) | [pricing](https://aws.amazon.com/kms/pricing/), [limits](https://docs.aws.amazon.com/kms/latest/developerguide/requests-per-second.html) | [pricing](https://cloud.google.com/kms/pricing), [quotas](https://docs.cloud.google.com/kms/quotas) | [pricing](https://azure.microsoft.com/en-us/pricing/details/key-vault/), [limits](https://learn.microsoft.com/en-us/azure/key-vault/general/service-limits) |

#### How to choose

- **Choose a cloud key service** when your systems already live in that cloud, you want the provider to keep the service running, and your rules allow the master key to be held by that provider.
- **Choose OpenBao** (or another key server you run yourself) when the master key must stay on your own machines or inside your own country, when you run in your own data centre or across several clouds, or when the per-request price becomes large at your volume.
- Whichever you choose, the lesson of Part 7 still holds: **losing the master key means losing the data**, and a key service that is down stops your application.

#### What the two functions look like with a cloud key service

Sketches to show the shape of the change. They have **not been run** as part of this repository; check them against each provider's current documentation.

```python
# AWS KMS (library: boto3)
import boto3
kms = boto3.client("kms")

def wrap_key(key):                  # seal a record key
    return kms.encrypt(KeyId=MASTER_KEY_NAME, Plaintext=key)["CiphertextBlob"]

def unwrap_key(wrapped_key):        # open an envelope
    return kms.decrypt(KeyId=MASTER_KEY_NAME, CiphertextBlob=wrapped_key)["Plaintext"]
```

```python
# Google Cloud KMS (library: google-cloud-kms)
from google.cloud import kms
client = kms.KeyManagementServiceClient()

def wrap_key(key):
    return client.encrypt(request={"name": MASTER_KEY_NAME, "plaintext": key}).ciphertext

def unwrap_key(wrapped_key):
    return client.decrypt(request={"name": MASTER_KEY_NAME, "ciphertext": wrapped_key}).plaintext
```

```python
# Azure Key Vault (libraries: azure-identity, azure-keyvault-keys)
from azure.identity import DefaultAzureCredential
from azure.keyvault.keys.crypto import CryptographyClient, KeyWrapAlgorithm
crypto = CryptographyClient(MASTER_KEY_NAME, DefaultAzureCredential())   # MASTER_KEY_NAME = the key's address

def wrap_key(key):
    return crypto.wrap_key(KeyWrapAlgorithm.rsa_oaep_256, key).encrypted_key

def unwrap_key(wrapped_key):
    return crypto.unwrap_key(KeyWrapAlgorithm.rsa_oaep_256, wrapped_key).key
```

Notice what is missing from all three: the access card (`token`). With a cloud key service, the application proves who it is through the cloud's own identity system, so no card is passed around in code.

A worked example with one of these services is planned as a later addition to this repository.

### Where the numbers come from

- **Measured numbers:** OpenBao 2.7.4, 2 CPU cores, with the load tool on the same machine, learning mode, no encrypted connection, no access log. They show the order of magnitude; a real deployment will be lower per core.
- **Cloud prices and limits:** list values read from the official pages linked in the table on **24 December 2026**. They change; the links are the source of truth.
- **Estimates:** the "one billion customers" table is simple arithmetic from the measured numbers, not a promise.

---

<a name="vi"></a>

## 🇻🇳 Tiếng Việt

1. **Có chạy được ở quy mô lớn không?** — OpenBao chịu được bao nhiêu việc, và vì sao cách thiết kế trong bài học giữ cho tải đó nhỏ.
2. **Tốn bao nhiêu tiền?** — cái gì miễn phí, bạn còn phải trả cho cái gì, và giá so với dịch vụ giữ chìa của các đám mây lớn thế nào.

> **Trả lời ngắn.** OpenBao là phần mềm mã nguồn mở, miễn phí (giấy phép Mozilla Public License 2.0, do OpenSSF thuộc Linux Foundation quản lý). Không có phí bản quyền và không tính tiền theo số lần gọi; bạn trả tiền cho máy chủ và cho những người giữ máy chủ luôn chạy và có bản sao lưu. OpenBao cũng hiếm khi là chỗ nghẽn: ứng dụng hỏi OpenBao **một lần cho mỗi khách**, không phải một lần cho mỗi dòng dữ liệu, nên tải đi theo số khách đang phục vụ — không phụ thuộc database to hay nhỏ.

### 1. OpenBao có chạy được ở quy mô lớn không?

Lý do nằm ở cách thiết kế mà bài học này dạy, nhiều hơn là ở tốc độ thuần túy:

- OpenBao được hỏi **một lần cho mỗi khách**, để bóc phong bì của khách đó. Nó **không** bị hỏi một lần cho mỗi dòng dữ liệu hay mỗi giao dịch.
- Việc khóa và mở hồ sơ thật diễn ra ngay trong ứng dụng của bạn, trong bộ nhớ, bằng chìa hồ sơ.
- Vì vậy tải của OpenBao đi theo số khách đang được phục vụ, còn database to hay nhỏ không ảnh hưởng tới nó.

#### Số đo trên một máy nhỏ

OpenBao 2.7.4 trên máy **2 nhân CPU**, công cụ tạo tải chạy chung trên chính 2 nhân đó, chế độ học, không mã hóa đường truyền, không ghi sổ truy cập:

| Việc nhờ OpenBao | Kết quả |
|---|---|
| Bóc một phong bì mỗi lần gọi | khoảng **8.000 lần mỗi giây**, thời gian chờ thường gặp khoảng 1 phần nghìn giây |
| Bọc một chìa hồ sơ mỗi lần gọi | khoảng **8.000 lần mỗi giây** |
| Bóc 200 phong bì trong một lần gọi | khoảng **250.000 phong bì mỗi giây** |
| Bọc lại 200 phong bì trong một lần gọi, sau khi đổi chìa tổng | khoảng **130.000 phong bì mỗi giây** |

Hệ thống thật có thêm đường truyền mã hóa, sổ ghi truy cập và chạy trên máy riêng, nên con số trên mỗi nhân sẽ thấp hơn — hãy đo trên máy của bạn. Mặc định OpenBao 2.7.4 cũng từ chối yêu cầu quá lớn: lô 400 phong bì được nhận, lô 500 bị từ chối, nên mỗi lô chỉ nên vài trăm.

#### Với một tỷ khách thì sao

Phép tính đơn giản từ các số đo trên. Đây là ước lượng để thấy cỡ độ lớn, không phải lời cam kết.

| Tình huống | Việc của OpenBao | So với máy nhỏ ở trên |
|---|---|---|
| Một ngày phục vụ 100 triệu khách, mỗi khách bóc một phong bì | trung bình khoảng 1.160 lần mỗi giây | thấp hơn nhiều so với 8.000 lần mỗi giây |
| Cũng ngày đó, giờ cao điểm gấp 5 lần trung bình | khoảng 5.800 lần mỗi giây | vẫn dưới 8.000 lần mỗi giây |
| Ứng dụng giữ chìa hồ sơ đã bóc trong bộ nhớ vài phút | số lần gọi còn ít hơn nữa | |
| Đổi chìa tổng và bọc lại toàn bộ 1.000.000.000 phong bì | 1 tỷ ÷ 130.000 mỗi giây | khoảng **2 giờ** làm việc của OpenBao |

Ở dòng cuối, phần chậm là database phải ghi một tỷ phong bì mới, còn OpenBao là phần nhanh. Hồ sơ của khách không hề bị đụng tới — đó chính là lý do phải có hai lớp chìa.

Ba thứ quyết định sức chịu tải thật nhiều hơn tốc độ của OpenBao: chạy bao nhiêu máy OpenBao để một máy hỏng không làm ứng dụng dừng; ứng dụng được giữ chìa hồ sơ đã bóc trong bộ nhớ bao lâu; và database ghi nhanh tới đâu.

### 2. OpenBao tốn bao nhiêu tiền?

Bản thân OpenBao miễn phí: phát hành theo giấy phép Mozilla Public License 2.0 và do Open Source Security Foundation (OpenSSF) thuộc Linux Foundation quản lý. Không có phí bản quyền, không tính tiền theo số lần gọi. ([giấy phép và cách quản lý](https://openbao.org/docs/policies/osps-baseline))

"Miễn phí" không có nghĩa là "không tốn gì": bạn tự chạy máy chủ, và tự chịu trách nhiệm giữ cho nó luôn hoạt động và được sao lưu. Những máy chủ đó — và những người trông coi chúng — là chi phí của bạn.

Ngược lại, dịch vụ giữ chìa của đám mây tính tiền theo chìa và theo số lần gọi. Với giá niêm yết **0,03 USD cho 10.000 lần gọi**:

- bóc 100 triệu phong bì mỗi ngày là khoảng 3 tỷ lần gọi mỗi tháng — khoảng **9.000 USD mỗi tháng**;
- bọc lại một tỷ phong bì một lần là khoảng **3.000 USD**, và với giới hạn 10.000 lần gọi mỗi giây thì mất khoảng 28 giờ.

> Giá và giới hạn dưới đây được đọc từ trang chính thức ngày **24/12/2026**. Các con số thay đổi theo thời gian — hãy mở link trước khi quyết định.

### 3. Dùng dịch vụ giữ chìa khác thay cho OpenBao

Thiết kế này không phụ thuộc vào OpenBao. Bất kỳ dịch vụ nào **giữ được chìa tổng ở bên trong nó** và **bọc, bóc hộ những mẩu dữ liệu nhỏ khi được nhờ** đều thay được. Các nhà cung cấp đám mây gọi loại dịch vụ này là **KMS** (key management service — dịch vụ quản lý chìa).

#### Code đổi chỗ nào, không đổi chỗ nào

| Phần của bài | Có đổi không? |
|---|---|
| `tao_chia`, `khoa`, `mo` (làm chìa hồ sơ, khóa, mở) | **Không.** Thuần Python |
| Các bảng trong database và mọi hàm đọc ghi hồ sơ khách | **Không** |
| `boc_chia`, `mo_boc` (bọc chìa, bóc phong bì) | **Có.** Hai hàm này gọi dịch vụ giữ chìa |
| Đổi chìa tổng và bọc lại phong bì (cụm 6) | **Có** |
| Thẻ ra vào và bảng quyền (cụm 4) | **Có.** Mỗi dịch vụ có cách riêng để nói ai được làm gì |

Tức là chuyển sang dịch vụ giữ chìa khác thì chỉ viết lại hai hàm ngắn và phần phân quyền.

#### Bốn việc như nhau, mỗi dịch vụ gọi một tên

| Việc trong bài | OpenBao | AWS KMS | Google Cloud KMS | Azure Key Vault |
|---|---|---|---|---|
| Bọc chìa hồ sơ | `encrypt` | `Encrypt` | `encrypt` | `wrapKey` |
| Bóc phong bì | `decrypt` | `Decrypt` | `decrypt` | `unwrapKey` |
| Đổi chìa tổng | `rotate` | key rotation | tạo phiên bản chìa mới | tạo phiên bản chìa mới |
| Bọc lại phong bì bằng chìa tổng mới | `rewrap` | `ReEncrypt` | bóc rồi bọc lại | bóc rồi bọc lại |
| Ai được làm gì | bảng quyền và thẻ | IAM và key policy | IAM | access policy hoặc gán vai trò |

#### So sánh các lựa chọn

| | OpenBao (tự chạy) | AWS KMS | Google Cloud KMS | Azure Key Vault |
|---|---|---|---|---|
| Giá dịch vụ | không | 1 USD mỗi chìa mỗi tháng, cộng 0,03 USD cho 10.000 lần gọi | 0,06 USD mỗi phiên bản chìa loại phần mềm mỗi tháng, cộng 0,03 USD cho 10.000 lần gọi | tính theo 10.000 lần gọi; xem trang giá |
| Giới hạn tốc độ mặc định | tùy máy của bạn | 10.000 lần gọi mỗi giây ở một số vùng, tới 100.000 ở ba vùng; xin nâng được | tính bằng "token" theo từng project từ tháng 2/2026; xem trang hạn mức | 4.000 lần gọi trong 10 giây cho mỗi vault, với chìa loại phần mềm |
| Ai giữ chìa tổng | bạn | nhà cung cấp | nhà cung cấp | nhà cung cấp |
| Ai lo cho nó chạy | bạn | nhà cung cấp | nhà cung cấp | nhà cung cấp |
| Chạy được khi không có Internet hoặc ngoài đám mây | có | không | không | không |
| Trang chính thức | [tài liệu](https://openbao.org/docs/) | [giá](https://aws.amazon.com/kms/pricing/), [giới hạn](https://docs.aws.amazon.com/kms/latest/developerguide/requests-per-second.html) | [giá](https://cloud.google.com/kms/pricing), [hạn mức](https://docs.cloud.google.com/kms/quotas) | [giá](https://azure.microsoft.com/en-us/pricing/details/key-vault/), [giới hạn](https://learn.microsoft.com/en-us/azure/key-vault/general/service-limits) |

#### Chọn thế nào

- **Chọn dịch vụ giữ chìa của đám mây** khi hệ thống của bạn đã nằm trên đám mây đó, bạn muốn nhà cung cấp lo việc giữ cho dịch vụ chạy, và quy định của bạn cho phép nhà cung cấp đó giữ chìa tổng.
- **Chọn OpenBao** (hoặc một máy chủ giữ chìa khác do bạn tự chạy) khi chìa tổng phải nằm trên máy của chính bạn hoặc trong nước, khi bạn chạy ở trung tâm dữ liệu riêng hoặc trên nhiều đám mây, hoặc khi tiền tính theo số lần gọi trở nên lớn ở quy mô của bạn.
- Chọn gì thì bài học của cụm 7 vẫn đúng: **mất chìa tổng là mất dữ liệu**, và dịch vụ giữ chìa ngừng thì ứng dụng ngừng.

#### Hai hàm đó trông thế nào với dịch vụ đám mây

Đây là phác thảo để thấy hình dạng của thay đổi. Chúng **chưa được chạy thử** trong repo này; hãy đối chiếu với tài liệu hiện hành của từng nhà cung cấp.

```python
# AWS KMS (thư viện: boto3)
import boto3
kms = boto3.client("kms")

def boc_chia(chia):
    return kms.encrypt(KeyId=TEN_CHIA_TONG, Plaintext=chia)["CiphertextBlob"]

def mo_boc(chia_da_boc):
    return kms.decrypt(KeyId=TEN_CHIA_TONG, CiphertextBlob=chia_da_boc)["Plaintext"]
```

```python
# Google Cloud KMS (thư viện: google-cloud-kms)
from google.cloud import kms
client = kms.KeyManagementServiceClient()

def boc_chia(chia):
    return client.encrypt(request={"name": TEN_CHIA_TONG, "plaintext": chia}).ciphertext

def mo_boc(chia_da_boc):
    return client.decrypt(request={"name": TEN_CHIA_TONG, "ciphertext": chia_da_boc}).plaintext
```

```python
# Azure Key Vault (thư viện: azure-identity, azure-keyvault-keys)
from azure.identity import DefaultAzureCredential
from azure.keyvault.keys.crypto import CryptographyClient, KeyWrapAlgorithm
crypto = CryptographyClient(TEN_CHIA_TONG, DefaultAzureCredential())   # TEN_CHIA_TONG = địa chỉ của chìa

def boc_chia(chia):
    return crypto.wrap_key(KeyWrapAlgorithm.rsa_oaep_256, chia).encrypted_key

def mo_boc(chia_da_boc):
    return crypto.unwrap_key(KeyWrapAlgorithm.rsa_oaep_256, chia_da_boc).key
```

Hãy để ý thứ biến mất trong cả ba đoạn: chiếc thẻ ra vào (`the`). Với dịch vụ đám mây, ứng dụng chứng minh mình là ai qua hệ thống định danh của chính đám mây đó, nên không còn chiếc thẻ nào phải truyền trong code.

Một ví dụ chạy được với một trong các dịch vụ này sẽ được bổ sung vào repo sau.

### Số liệu lấy từ đâu

- **Số đo:** OpenBao 2.7.4, máy 2 nhân CPU, công cụ tạo tải chạy chung máy, chế độ học, không mã hóa đường truyền, không ghi sổ truy cập. Đây là số để thấy cỡ độ lớn; hệ thống thật sẽ thấp hơn trên mỗi nhân.
- **Giá và giới hạn của các đám mây:** giá niêm yết đọc từ các trang chính thức có link trong bảng, ngày **24/12/2026**. Các con số thay đổi; link là nguồn đáng tin.
- **Ước lượng:** bảng "một tỷ khách" là phép tính đơn giản từ các số đo, không phải lời cam kết.

---

<p align="center">
  <sub>Xem thêm: <a href="README.vi.md">README (Tiếng Việt)</a> · <a href="README.md">README (English)</a> · <a href="notebooks/README.md">Notebooks</a></sub>
</p>
