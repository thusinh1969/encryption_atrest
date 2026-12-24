<div align="center">

# 🔐 Who can open An's file?

**A hands-on envelope encryption (DEK/KEK) tutorial for data at rest:**
**AES-GCM, key rotation and key management with OpenBao (the open-source Vault fork), Python, DuckDB and PostgreSQL.**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![OpenBao](https://img.shields.io/badge/OpenBao-2.7.4-FFB000)](https://openbao.org/)
[![DuckDB](https://img.shields.io/badge/DuckDB-one%20file%20database-FFF000?logo=duckdb&logoColor=black)](https://duckdb.org/)
[![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04-E95420?logo=ubuntu&logoColor=white)](https://ubuntu.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**English** · [Tiếng Việt](README.vi.md)

</div>

---

## Why this repository exists

Data security has never been this difficult. Data no longer sits behind one locked door: it lives
on servers, laptops, cloud storage, backups and snapshots, in exports and in third-party services.
A copy can leave through a stolen disk, a misconfigured bucket, an over-privileged account, a
vendor, or a single line of code. No single wall keeps everything out, and rules alone cannot
protect a copy that is already gone. Every team has to defend the data it holds — everywhere that
data goes.

Personal data is the most valuable thing in those databases, and the most damaging to lose:
names, identity numbers, addresses, health records, orders, test results. When a database like
that is copied, **strong encryption at rest is the last line of defence you control**. It turns a
stolen copy into useless noise — but only when the keys are handled as carefully as the data:
kept apart from it, wrapped before storage, never exported, separate for every customer, rotated
when needed, and out of reach of the people who should not have them.

That is what this repository teaches. Most material on the subject stops at theory or ties you to
one vendor's cloud. This is a free, vendor-neutral, hands-on lab: you build the whole scheme in
Python, let OpenBao hold the keys, store the data in DuckDB (or PostgreSQL), and then try to break
your own work — copy the database, change one byte, swap two records, steal an access card, rotate
the master key, lose it on purpose.

**What this repository is**

- A complete, runnable lab on encryption at rest using the two-layer key model
  (envelope encryption): 9 parts, 48 code cells, 68 built-in checks.
- Free, self-contained and safe to experiment with: it runs on a laptop, needs no cloud account,
  no prior security background; the lesson itself needs no `sudo`; all data is fake.
- Documented in English and Vietnamese. The notebook's text is in Vietnamese (this README is the
  English entry point). The main edition uses DuckDB; the optional
  [`postgresql/`](postgresql/) edition runs the same lesson on PostgreSQL.

**Who it is for**

Developers, backend and database engineers, DevSecOps and security engineers, students and
trainers — anyone who stores another person's data and wants to protect it, and to prove that it
is protected rather than simply believe it.

By the end of the lab you will be able to answer the only question that matters — if someone
copies this database, can they read your users' records? — with a confident **no**, and to
explain exactly why, where the limits are, and what a real production system needs on top of this.

## The one question

You write software for a pharmacy. The database holds names, birthdays, orders and lab results.
One day, someone will copy that whole database. It happens to companies of every size.

> **The thief has copied the entire database. Can they read An's file?**

This lesson lets you answer that question yourself, by building the protection step by step and then trying to break it with your own hands.

No security background is needed. If you can read basic Python, you can do this.

## The idea in one minute

Picture a row of filing cabinets.

- Every customer has **their own cabinet** and **their own key** for it. We call it the **record key**.
- A record key is never left lying around. It is put in a **sealed envelope**, and the envelope is stored right next to the cabinet.
- Only **one master key** can open the envelopes. The master key lives inside a **safe** and never leaves it. That safe is **OpenBao**.

```mermaid
flowchart LR
    A["An's file"] -- "locked with An's record key" --> B["Locked file"]
    C["An's record key"] -- "sealed by OpenBao with the master key" --> D["Sealed envelope"]
    B --> E[("Database")]
    D --> E
    F["Master key"] -.- G["stays inside OpenBao, always"]
```

A thief who copies the database gets locked cabinets and sealed envelopes. Without the master key they cannot open an envelope, so they have no record key, so they cannot open a cabinet.

That is the whole idea. The rest of the lesson is doing it for real, and testing whether it holds.

<details>
<summary><b>The names you will meet in other books</b></summary>

| In this lesson | Usual name |
|---|---|
| Record key | DEK, data encryption key |
| Master key | KEK, key encryption key |
| Sealed envelope | Wrapped DEK |
| The two-layer design | Envelope encryption |
| Data protected while stored on disk | Encryption at rest |

The lesson uses the plain names on purpose. The usual names are collected in the last part of the notebook, after you already know what each thing is.

</details>

## What you will do

The lesson is a Jupyter notebook split into 9 parts. There are two complete editions, both in [`notebooks/`](notebooks/):

| Notebook | Language | Names in the code |
|---|---|---|
| [`notebooks/Workshop_en.ipynb`](notebooks/Workshop_en.ipynb) | English | English names (`lock`, `unlock`, `wrap_key`…) |
| [`notebooks/Workshop_vi.ipynb`](notebooks/Workshop_vi.ipynb) | Tiếng Việt | Vietnamese names (`khoa`, `mo`, `boc_chia`…) |

The two editions are exact counterparts: the same 9 parts, the same 48 code cells and the same 68 built-in checks. Pick the one in the language you prefer; the examples below use the English edition.

Each code cell is one small experiment, and above every cell you will find **why we do it**, **what each parameter means**, and **what you should see**.

| Part | You will | Question it answers |
|:---:|---|---|
| 0 | Check your tools and learn the "start over" button | What if I break something? |
| 1 | Lock and unlock with a single key, in plain Python | What does "locking data" really mean? |
| 2 | Create the master key inside OpenBao | Where can a key be kept safely? |
| 3 | Store customer files in a database | What is really inside the database? |
| 4 | Hand out access cards for different roles | Who may ask OpenBao for what? |
| 5 | Play the thief | What can be read from a stolen copy? |
| 6 | Replace the master key | Do we have to re-lock a million files? |
| 7 | Switch OpenBao off, then lose the master key | What happens when the safe fails? |
| 8 | Rewrite it from memory | Can I build this on my own? |

> **About the key counter's name.** OpenBao's key-and-lock service is switched on under a name we choose ourselves: `My-Key-Counter` in the English edition, `Tên-Quầy-Tổng` in the Vietnamese edition. That name lives in the variable `COUNTER_NAME` (`TEN_QUAY` in the Vietnamese edition), and every address is built by one small function, `counter_path()` (`duong_dan_quay()` in the Vietnamese edition) — change the name in one place and everything follows. It is our own label on the path, not a fixed keyword.

By the end you will have written five short functions yourself. Here are the two most important ones, slightly shortened:

```python
def lock(key, content, label):
    nonce = os.urandom(12)                     # a fresh number for every lock
    plain = json.dumps(content).encode()       # turn the data into bytes
    cipher = AESGCM(key)                       # put the key into the lock
    return nonce, cipher.encrypt(nonce, plain, label.encode())

def unlock(key, nonce, locked, label):
    cipher = AESGCM(key)
    return json.loads(cipher.decrypt(nonce, locked, label.encode()))
```

## Step-by-step: install and run on Ubuntu

No security background and no cloud account are needed. Everything runs on your own machine, and all data is fake.

### Step 1 — Get Python's basic tools

Skip this step if you already work inside your own venv or conda environment.

```bash
sudo apt update && sudo apt install -y python3 python3-venv git
```

### Step 2 — Get the lesson

```bash
git clone https://github.com/thusinh1969/encryption_atrest.git
cd encryption_atrest
```

### Step 3 — Install the lab's tools

```bash
bash install.sh
```

This installs 5 Python libraries and downloads OpenBao 2.7.4 (about 75 MB) into `.bin/` inside this folder, verified against the official release checksum.

- It installs into the Python you are already using. If that Python refuses (Ubuntu's system Python does), it creates a private `.venv` inside this folder and uses that.
- It does not use `sudo`, does not install a database server, and does not change anything outside this folder.

### Step 4 — Run the built-in self-check

```bash
bash kiem_tra.sh en     # English edition  (Workshop_en.ipynb)
# or
bash kiem_tra.sh vi     # Vietnamese edition (Workshop_vi.ipynb)
```

The script runs every cell of the chosen notebook without a browser. When it finishes it prints `ĐẠT / PASS` and writes the results to `notebooks/Workshop_DaChay_en.ipynb` (or `notebooks/Workshop_DaChay_vi.ipynb`).

### Step 5 — Open the notebook and work through it

```bash
bash teach.sh en        # English edition
# or
bash teach.sh vi        # Vietnamese edition
```

JupyterLab opens in your browser with the notebook. Press `Shift + Enter` on each cell, from top to bottom.

**How to work through it:**

1. Read the short text above the cell first: **why we do this**, **what is in the cell**, **what to expect**.
2. Run the cell with `Shift + Enter`.
3. Look for `✅ As expected` (Vietnamese edition: `✅ Đúng kỳ vọng`). If you see `Not as expected`, run cell **0.2** and start again from part 2 — nothing is broken.
4. When you finish, run the **last cell** to stop OpenBao.
5. You can start over at any time (see below). All data is fake.

> **Choosing the language.** If you leave out `en` / `vi`, the scripts follow your system language (`LANG`): `vi*` opens the Vietnamese edition, anything else opens the English edition. You can also set `LAB_LANG=en` or `LAB_LANG=vi`.
>
> **No screen or a remote machine:** run `bash teach.sh en --no-browser` (or `vi --no-browser`) and open the address it prints.

## Starting and stopping OpenBao

```bash
bash start_openbao.sh     # start a brand-new, empty OpenBao (stops the old one first)
bash stop_openbao.sh      # stop it
bash status_openbao.sh    # is it running?
```

| | |
|---|---|
| Address | `http://127.0.0.1:8211` (deliberately not the default port 8200) |
| Admin card for the lesson | `the-quan-tri-chi-dung-trong-lop` |
| Log file | `.lab/openbao.log` |
| Change the port | `export LAB_OPENBAO=127.0.0.1:8222` |

OpenBao runs here in **learning mode**: it keeps everything in memory. Stop it and everything is gone, which makes starting over quick. Part 7 shows why a real system must never run this way.

The notebook can also start OpenBao by itself, so running `start_openbao.sh` first is optional.

## Start over at any time

Breaking things is part of the lesson. All data is fake.

| You want to | Do this |
|---|---|
| Start over from inside the notebook | Run cell **0.2**, then continue from part 2 |
| Redo only part 5, 6 or 7 | Run the first cell of that part |
| Start over from the terminal | `bash reset.sh`, then run cell 0.2 in the notebook |
| Remove everything the lesson created | `bash stop_openbao.sh`, then delete the `.lab` folder |

The whole database is one file in `.lab/`: `pharmacy.duckdb` in the English edition, `nha_thuoc.duckdb` in the Vietnamese edition. Starting over simply deletes it.

## Optional: the PostgreSQL edition

The main lesson stores data in DuckDB so that nothing extra has to be installed. The same lesson on PostgreSQL lives in [`postgresql/`](postgresql/), with its own short guide. It has the same two language editions in `notebooks/`:

- `notebooks/Workshop_PostgreSQL_en.ipynb` — English
- `notebooks/Workshop_PostgreSQL_vi.ipynb` — Tiếng Việt

After installing the main edition:

```bash
cd postgresql
# prepare PostgreSQL (Ubuntu, Docker or your own) — see postgresql/README.md
bash install.sh
bash kiem_tra.sh en     # or: vi
bash teach.sh en        # or: vi
```

It is optional, and the main lesson does not depend on it.

## OpenBao: does it scale, and what does it cost?

OpenBao is free, open-source software (Mozilla Public License 2.0, under the OpenSSF of the Linux Foundation): no licence fee, no charge per request. You pay for the machines and for the people who keep them running and backed up. And it is rarely the bottleneck in the design this lesson teaches: OpenBao is asked **once per customer** to open that customer's sealed envelope, not once per row, so its load follows the number of customers served while locking and unlocking records happens inside your app.

- Measured on 2 CPU cores with OpenBao 2.7.4: about **8,000 envelopes opened per second** when one envelope is opened per request (typical wait around 1 ms), and about **250,000 envelopes per second** when 200 are opened in one request.
- At that pace, serving 100 million customers a day (one envelope each) is about 1,160 requests per second on average — well inside the measured figure.
- Cloud key services charge per request instead: at a list price of $0.03 per 10,000 requests, 100 million envelopes a day comes to about $9,000 a month.

Only two small functions (`wrap_key` / `unwrap_key`) talk to the key service, so another service can take OpenBao's place if needed.

📄 **Full details — measured numbers, the one-billion-customer estimate, and a cost and feature comparison with AWS KMS, Google Cloud KMS and Azure Key Vault:** [`OpenBao_KMS.md`](OpenBao_KMS.md)

## What is in this repository

| Path | Purpose |
|---|---|
| `notebooks/Workshop_en.ipynb` | The lesson — English edition (English text and English code names) |
| `notebooks/Workshop_vi.ipynb` | The lesson — Vietnamese edition (Vietnamese text and Vietnamese code names) |
| `notebooks/Workshop_DaChay_en.ipynb` | The English lesson already run, with the output of every cell, for preview or comparison |
| `notebooks/Workshop_DaChay_vi.ipynb` | The Vietnamese lesson already run, with the output of every cell |
| `notebooks/Workshop_PostgreSQL_en.ipynb`, `notebooks/Workshop_PostgreSQL_vi.ipynb` | The optional PostgreSQL edition, English and Vietnamese |
| `notebooks/Workshop_PostgreSQL_DaChay_en.ipynb`, `notebooks/Workshop_PostgreSQL_DaChay_vi.ipynb` | The PostgreSQL edition already run, with every output |
| `lab_tools.py` | Helpers for the Vietnamese edition: start and stop OpenBao, open the database, print tables. No locking code lives here; you write that yourself |
| `lab_tools_en.py` | The same helpers for the English edition |
| `install.sh`, `install_bao.py`, `requirements.txt` | Installation |
| `start_openbao.sh`, `stop_openbao.sh`, `status_openbao.sh` | Control OpenBao |
| `reset.sh` | Start over |
| `teach.sh` | Open a lesson notebook in the browser: `bash teach.sh en` or `vi` |
| `kiem_tra.sh` | Run a whole lesson notebook without a browser: `bash kiem_tra.sh en` or `vi` |
| `postgresql/` | Setup, helpers and guide for the PostgreSQL edition |
| `OpenBao_KMS.md` | Scale, cost, and comparison with cloud key services (English + Tiếng Việt) |

## What has been tested

On **Ubuntu 24.04, x86-64, Python 3.13**, with the real **OpenBao 2.7.4**, DuckDB 2.0.1, cryptography 50.0.1 and 51.0.1:

- Unpacking into an empty folder, then `install.sh` and `kiem_tra.sh`: all 48 code cells run and all 68 built-in checks pass. This was repeated with a plain Python, an active venv, and a Python that refuses `pip` (automatic `.venv`).
- The start, stop, status and reset scripts: repeated calls, calls from another folder, and a port already taken by another program.
- Every "start over" path in the notebook, including abandoning the lesson halfway and coming back in a new session.
- The optional PostgreSQL edition, on PostgreSQL 16.16: the same 48 cells and 68 checks pass.
- After the key-counter naming change, all four editions (Vietnamese and English, DuckDB and PostgreSQL) were re-run end to end on Linux x86-64 (Python 3.10, real OpenBao 2.7.4, DuckDB 1.5.6, cryptography 43.0.3; PostgreSQL 17.12, psycopg 3.3.10): all 48 code cells and all 68 checks pass in each.

**Not tested yet:** Ubuntu's own Python 3.12 and other Python versions from 3.9 to 3.12, macOS, ARM64 machines, and clicking through every cell by hand in the browser (cells were run with `nbconvert`). If something fails on your machine, please open an issue and include the last lines printed by `install.sh` or `kiem_tra.sh`.

## Safety

This repository is for learning.

- Use fake data only. Never point this lesson at an OpenBao that serves real work.
- The admin card is written in `lab_tools.py` (Vietnamese edition) and `lab_tools_en.py` (English edition). That is acceptable in a classroom and nowhere else.
- Part 8 of the notebook lists what a real system needs and this lesson leaves out: storage on disk and backups for OpenBao, encrypted connections, short-lived access cards that are never written in code, and a record of who opened what.

## Contributing

Corrections, clearer wording and translations are welcome. Please keep the two rules of the lesson: explain every new word the first time it appears, and make every cell say why it exists and what the reader should see.

## Keywords

encryption at rest · envelope encryption · DEK · KEK · AES-GCM · key rotation · key management · OpenBao · Vault (open-source fork) · Python · DuckDB · PostgreSQL · Jupyter notebook · hands-on tutorial · English · Tiếng Việt

## License

Released under the MIT License. See [`LICENSE`](LICENSE).
