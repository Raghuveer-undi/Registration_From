"""Runs a PostgreSQL server just for this form, using the installed PostgreSQL programs.

python local_db.py setup   Create the server and write its login to .env
python local_db.py start   Start it if it is set up and not already running
python local_db.py stop    Stop it
"""

import os
import secrets
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

from dotenv import dotenv_values

ENV_FILE = Path(__file__).resolve().parent / ".env"
# Outside OneDrive: syncing the files of a running database can damage them.
DEFAULT_DIR = Path.home() / "registration-form-db"
PORT = 5433


def program(name: str, version: str | None = None) -> str:
    root = Path(os.environ["ProgramFiles"]) / "PostgreSQL"
    found = [
        path
        for path in root.glob(f"*/bin/{name}.exe")
        if version is None or path.parts[-3] == version
    ]
    if not found:
        sys.exit(f"PostgreSQL {version or ''} was not found in {root}.")
    return str(max(found, key=lambda path: float(path.parts[-3])))


def run(*command: str) -> int:
    # A hidden console of its own keeps the server running after Ctrl+C or closing the window.
    return subprocess.run(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NO_WINDOW,
    ).returncode


def setup() -> None:
    if DEFAULT_DIR.exists():
        sys.exit(f"{DEFAULT_DIR} already exists. Nothing was changed.")
    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", PORT)) == 0:
            sys.exit(f"Port {PORT} is already in use. Nothing was changed.")

    password = secrets.token_urlsafe(24)
    with tempfile.TemporaryDirectory() as folder:
        password_file = Path(folder) / "password"
        password_file.write_text(password)
        if run(
            program("initdb"), "-D", str(DEFAULT_DIR), "-U", "postgres", "-A", "scram-sha-256",
            f"--pwfile={password_file}", "-E", "UTF8", "--locale=C",
        ):
            sys.exit("Could not create the database server.")
    with open(DEFAULT_DIR / "postgresql.conf", "a", encoding="utf-8") as config:
        config.write(f"\nport = {PORT}\nlisten_addresses = '127.0.0.1'\n")
    ENV_FILE.write_text(
        "# Login for the form's own PostgreSQL server. Never share this file.\n"
        f"DB_HOST=127.0.0.1\nDB_PORT={PORT}\nDB_NAME=registration_db\n"
        f"DB_USER=postgres\nDB_PASSWORD='{password}'\nLOCAL_DB_DIR='{DEFAULT_DIR.as_posix()}'\n",
        encoding="utf-8",
    )
    print(f"Created a PostgreSQL server in {DEFAULT_DIR}")
    control("start")


def control(action: str) -> None:
    folder = dotenv_values(ENV_FILE).get("LOCAL_DB_DIR")
    if not folder:
        return  # .env points at another PostgreSQL server.
    data = Path(folder)
    if not (data / "PG_VERSION").exists():
        sys.exit(f"The database folder {data} is missing.")
    pg_ctl = program("pg_ctl", (data / "PG_VERSION").read_text().strip())
    running = run(pg_ctl, "-D", folder, "status") == 0
    if running == (action == "start"):
        print(f"The form's database is already {'running' if running else 'stopped'}.")
        return
    log = data / "server.log"
    extra = ["-l", str(log)] if action == "start" else ["-m", "fast"]
    if run(pg_ctl, "-D", folder, "-w", *extra, action):
        sys.exit(f"Could not {action} the form's database. See {log}")
    print(f"The form's database is {'running' if action == 'start' else 'stopped'}.")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) == 2 else ""
    if command == "setup":
        setup()
    elif command in ("start", "stop"):
        control(command)
    else:
        sys.exit(__doc__)
