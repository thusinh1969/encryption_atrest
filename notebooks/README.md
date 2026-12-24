# Notebooks

| File | Language | Database | What it is |
|---|---|---|---|
| [`Workshop_en.ipynb`](Workshop_en.ipynb) | English | DuckDB | The lesson — English edition (English text and code names) |
| [`Workshop_vi.ipynb`](Workshop_vi.ipynb) | Tiếng Việt | DuckDB | Bài học — bản tiếng Việt (chữ và tên code tiếng Việt) |
| [`Workshop_DaChay_en.ipynb`](Workshop_DaChay_en.ipynb) | English | DuckDB | The English lesson already run, with every output |
| [`Workshop_DaChay_vi.ipynb`](Workshop_DaChay_vi.ipynb) | Tiếng Việt | DuckDB | Bản tiếng Việt đã chạy sẵn, có kết quả từng ô |
| [`Workshop_PostgreSQL_en.ipynb`](Workshop_PostgreSQL_en.ipynb) | English | PostgreSQL | Optional PostgreSQL edition — English |
| [`Workshop_PostgreSQL_vi.ipynb`](Workshop_PostgreSQL_vi.ipynb) | Tiếng Việt | PostgreSQL | Bản PostgreSQL tùy chọn — tiếng Việt |
| [`Workshop_PostgreSQL_DaChay_en.ipynb`](Workshop_PostgreSQL_DaChay_en.ipynb) | English | PostgreSQL | The PostgreSQL edition already run, with every output |
| [`Workshop_PostgreSQL_DaChay_vi.ipynb`](Workshop_PostgreSQL_DaChay_vi.ipynb) | Tiếng Việt | PostgreSQL | Bản PostgreSQL đã chạy sẵn, có kết quả từng ô |

Open a notebook from the repository root:

```bash
bash teach.sh en     # English edition (DuckDB)
bash teach.sh vi     # Vietnamese edition (DuckDB)
```

For the PostgreSQL edition, use the scripts in [`../postgresql/`](../postgresql/):

```bash
cd postgresql
bash teach.sh en     # or: vi
```

Run a notebook end to end without a browser: `bash kiem_tra.sh en` (or `vi`) in the same folder.
