"""
Helper tools for the English PostgreSQL edition of the lesson (optional).

The OpenBao start/stop part reuses lab_tools_en.py in the parent folder.
This file only adds: connect to PostgreSQL, drop the lesson's two tables, print tables.

From a terminal:
    python lab_tools_pg_en.py check     # check the tools
    python lab_tools_pg_en.py reset     # brand-new OpenBao + drop the lesson's two tables
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))      # use lab_tools_en.py in the parent folder

from lab_tools_en import (start_openbao, stop_openbao, openbao_running, find_bao_program,   # noqa: E402,F401
                          OPENBAO_ADDRESS, ADMIN_TOKEN, LAB_DIR)

# Address of the lesson's PostgreSQL: user "lab", password "lab", database "openbao_lab".
# Use another PostgreSQL:  export LAB_POSTGRES="postgresql://user:password@host:port/database"
POSTGRES_URL = os.environ.get("LAB_POSTGRES", "postgresql://lab:lab@127.0.0.1:5432/openbao_lab")


def connect_postgres():
    """Open a connection to the lesson's PostgreSQL. Every write takes effect immediately."""
    import psycopg
    try:
        return psycopg.connect(POSTGRES_URL, autocommit=True, connect_timeout=5)
    except psycopg.OperationalError as error:
        raise RuntimeError(
            "Could not connect to PostgreSQL at " + POSTGRES_URL.split("@")[-1] +
            ". See postgresql/README.md, section 'Prepare PostgreSQL'.\nThe machine said: " + str(error).strip()) from None


def drop_lab_tables(db):
    """Drop the lesson's two tables. Does not touch anything else in PostgreSQL."""
    # Also remove the tables left by the Vietnamese edition, so "start over" is clean either way.
    for table in ("records", "ho_so", "customers", "khach_hang"):
        db.execute("DROP TABLE IF EXISTS " + table)
    print("PostgreSQL: dropped the two lesson tables customers and records (if they existed).")


def _shorten(value, limit=28):
    if isinstance(value, (bytes, bytearray, memoryview)):
        value = bytes(value)
        text = value.hex()
        return text if len(text) <= limit else f"{text[:limit]}… ({len(value)} bytes)"
    text = str(value)
    return text if len(text) <= limit + 8 else text[:limit + 8] + "…"


def show_table(db, query, params=None):
    """Run a SELECT and print the result as a table. Long byte strings are shortened."""
    result = db.execute(query, params)
    column_names = [column.name for column in result.description]
    rows = [[_shorten(v) for v in row] for row in result.fetchall()]
    widths = [max(len(str(x)) for x in column) for column in zip(column_names, *rows)]
    print(" | ".join(t.ljust(w) for t, w in zip(column_names, widths)))
    print("-+-".join("-" * w for w in widths))
    for row in rows:
        print(" | ".join(v.ljust(w) for v, w in zip(row, widths)))
    print(f"({len(rows)} rows)")


def check_tools():
    """Check the machine has three things: the bao program, PostgreSQL, the libraries."""
    ready = True
    try:
        import subprocess
        version = subprocess.run([find_bao_program(), "version"], capture_output=True, text=True).stdout.strip()
        print("✅ OpenBao program :", version)
    except (FileNotFoundError, OSError):
        ready = False
        print("❌ No bao program found yet. In the parent folder run: bash install.sh")
    for name in ("psycopg", "cryptography", "requests"):
        try:
            print(f"✅ Library {name:13}: {__import__(name).__version__}")
        except ImportError:
            ready = False
            print(f"❌ Missing library {name}. Run: bash install.sh (in the postgresql folder)")
    if ready:
        try:
            db = connect_postgres()
            print("✅ PostgreSQL           :", db.execute("SHOW server_version").fetchone()[0])
            db.close()
        except RuntimeError as error:
            ready = False
            print("❌", error)
    print("\nAll tools are ready. You can start." if ready else "\nSomething is missing. Fix the ❌ lines before going on.")
    return ready


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    if action == "check":
        sys.exit(0 if check_tools() else 1)
    elif action == "reset":
        start_openbao()
        drop_lab_tables(connect_postgres())
        print("If the notebook is open: run again from cell 0.2.")
    else:
        print(__doc__)
        sys.exit(2)
