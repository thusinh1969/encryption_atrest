"""
Helper tools for the English edition of the lesson. This file ONLY does housekeeping:
start / stop OpenBao, open the DuckDB database, print tables.

The whole "lock and unlock data" part is NOT here. You write it yourself in the notebook,
because that is what you need to understand and remember.

From a terminal:
    python lab_tools_en.py start     # start a brand-new OpenBao
    python lab_tools_en.py stop      # stop OpenBao
    python lab_tools_en.py status    # is it running?
    python lab_tools_en.py reset     # brand-new OpenBao + delete the lesson database
    python lab_tools_en.py check     # check the tools

Classroom use only, fake data only. Never run a real system this way.
"""
import os
import shutil
import signal
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

WORK_DIR = Path(__file__).resolve().parent
LAB_DIR = WORK_DIR / ".lab"                        # OpenBao log and the lesson database
DB_FILE = LAB_DIR / "pharmacy.duckdb"              # the whole DuckDB database is one file

# Address of the classroom OpenBao. Port 8211 avoids other OpenBao instances (usually 8200).
OPENBAO_ADDRESS = "http://" + os.environ.get("LAB_OPENBAO", "127.0.0.1:8211")

# Admin card: it can do EVERYTHING in the classroom OpenBao.
# In a classroom we set it in advance for convenience. A real system never sets it in advance
# and never writes a card into code.
ADMIN_TOKEN = "the-quan-tri-chi-dung-trong-lop"

_PID_FILE = LAB_DIR / "bao.pid"
_open_db = None


# ----------------------------------------------------------------------------- OpenBao

def find_bao_program():
    """Find the bao program: LAB_BAO, then .bin/bao next to this file, then bao on the machine."""
    candidates = [os.environ.get("LAB_BAO"), str(WORK_DIR / ".bin" / "bao"), shutil.which("bao")]
    for path in candidates:
        if path and Path(path).is_file():
            return path
    raise FileNotFoundError("No bao program found yet. Run: bash install.sh")


def openbao_running():
    """Return True if the classroom OpenBao answers."""
    import requests
    try:
        session = requests.Session()
        session.trust_env = False                     # talk straight to this machine, no proxy
        return session.get(OPENBAO_ADDRESS + "/v1/sys/health", timeout=2).status_code == 200
    except requests.RequestException:
        return False


def _process_command(pid):
    """The command line of the process with this pid; empty string if it is not running."""
    result = subprocess.run(["ps", "-p", str(pid), "-o", "stat=,command="],
                            capture_output=True, text=True)
    line = result.stdout.strip()
    if not line or line.startswith("Z"):            # Z = already exited, waiting to be cleaned up
        return ""
    return line


def _port_in_use():
    import socket
    host, port = OPENBAO_ADDRESS[len("http://"):].rsplit(":", 1)
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex((host, int(port))) == 0


def stop_openbao(quiet=False):
    """Stop the classroom OpenBao. Everything it holds (including the master key) disappears with it."""
    if not _PID_FILE.exists():
        if not quiet:
            print("The classroom OpenBao is not running, nothing to stop.")
        return
    pid = int(_PID_FILE.read_text().strip())
    _PID_FILE.unlink()
    if "bao" in _process_command(pid):              # only stop it if it really is the bao program
        os.kill(pid, signal.SIGTERM)
        for _ in range(80):                         # wait up to 8 seconds
            try:
                os.waitpid(pid, os.WNOHANG)         # clean up if this Python session started it
            except ChildProcessError:
                pass
            if not _process_command(pid):
                break
            time.sleep(0.1)
        else:
            os.kill(pid, signal.SIGKILL)
    print("Classroom OpenBao stopped.")


def start_openbao():
    """
    Start a BRAND-NEW, empty OpenBao. If an old one is running, stop it first.

    OpenBao runs here in "learning mode" (-dev): everything is kept in memory, so stopping it
    loses everything. That is why calling this function again is how you "start OpenBao over".
    """
    program = find_bao_program()
    stop_openbao(quiet=True)
    if _port_in_use():
        raise RuntimeError(f"Another program is using {OPENBAO_ADDRESS}. Stop it, "
                           "or change the port first: export LAB_OPENBAO=127.0.0.1:8222")
    LAB_DIR.mkdir(exist_ok=True)
    log = open(LAB_DIR / "openbao.log", "w")
    process = subprocess.Popen(
        [program, "server", "-dev",
         "-dev-root-token-id=" + ADMIN_TOKEN,                        # set the admin card in advance
         "-dev-listen-address=" + OPENBAO_ADDRESS[len("http://"):],
         "-dev-no-store-token"],                                      # do not write the card to home
        stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    _PID_FILE.write_text(str(process.pid))
    for _ in range(150):                             # wait up to 30 seconds
        if openbao_running():
            print("Brand-new OpenBao is running at", OPENBAO_ADDRESS)
            return
        if process.poll() is not None:
            break
        time.sleep(0.2)
    _PID_FILE.unlink(missing_ok=True)
    raise RuntimeError("OpenBao did not start. See the reason in .lab/openbao.log")


# ----------------------------------------------------------------------------- DuckDB

def new_database():
    """
    Delete the old lesson database file (if any) and open a new, empty DuckDB database.
    Returns the connection for reading and writing. This is "start the database over".
    """
    import duckdb
    global _open_db
    if _open_db is not None:
        try:
            _open_db.close()
        except Exception:
            pass
    LAB_DIR.mkdir(exist_ok=True)
    for file in LAB_DIR.glob("*.duckdb*"):           # the database file, its side files, and "stolen" copies
        file.unlink()
    _open_db = duckdb.connect(str(DB_FILE))
    print("New, empty database:", DB_FILE.relative_to(WORK_DIR))
    return _open_db


@contextmanager
def transaction(db):
    """
    Group several writes into ONE block: either all of them are saved, or none is.
    Use:   with transaction(db):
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


def _shorten(value, limit=28):
    if isinstance(value, (bytes, bytearray, memoryview)):
        value = bytes(value)
        text = value.hex()
        return text if len(text) <= limit else f"{text[:limit]}… ({len(value)} bytes)"
    text = str(value)
    return text if len(text) <= limit + 8 else text[:limit + 8] + "…"


def show_table(db, query, params=None):
    """Run a SELECT and print the result as a table. Long byte strings are shortened."""
    result = db.execute(query, params or [])
    column_names = [column[0] for column in result.description]
    rows = [[_shorten(v) for v in row] for row in result.fetchall()]
    widths = [max(len(str(x)) for x in column) for column in zip(column_names, *rows)]
    print(" | ".join(t.ljust(w) for t, w in zip(column_names, widths)))
    print("-+-".join("-" * w for w in widths))
    for row in rows:
        print(" | ".join(v.ljust(w) for v, w in zip(row, widths)))
    print(f"({len(rows)} rows)")


# ----------------------------------------------------------------------------- check the tools

def check_tools():
    """Check the machine has what the lesson needs: the bao program and three Python libraries."""
    ready = True
    try:
        program = find_bao_program()
        version = subprocess.run([program, "version"], capture_output=True, text=True).stdout.strip()
        print("✅ OpenBao program :", version or program)
    except (FileNotFoundError, OSError) as error:
        ready = False
        print("❌", error)
    for name in ("duckdb", "cryptography", "requests"):
        try:
            library = __import__(name)
            print(f"✅ Library {name:13}: {library.__version__}")
        except ImportError:
            ready = False
            print(f"❌ Missing library {name}. Run: bash install.sh")
    print("\nAll tools are ready. You can start." if ready else "\nSomething is missing. Fix the ❌ lines before going on.")
    return ready


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    if action == "start":
        start_openbao()
        print("Admin card:", ADMIN_TOKEN)
        print("Log file  :", LAB_DIR / "openbao.log")
    elif action == "stop":
        stop_openbao()
    elif action == "status":
        print("Classroom OpenBao is RUNNING at" if openbao_running() else "Classroom OpenBao is NOT running at",
              OPENBAO_ADDRESS)
    elif action == "reset":
        start_openbao()
        for file in LAB_DIR.glob("*.duckdb*"):
            file.unlink()
        print("Lesson database deleted. If the notebook is open: run again from cell 0.2.")
    elif action == "check":
        sys.exit(0 if check_tools() else 1)
    else:
        print(__doc__)
        sys.exit(2)
