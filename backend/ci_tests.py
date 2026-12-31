"""Runs the tests against a temporary PostgreSQL server. Used by Jenkins.

The server is created for this run and deleted afterwards, so the tests never
touch the real database and need no password.
"""

import os
import secrets
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

from local_db import program

BACKEND = Path(__file__).resolve().parent
RESULTS = BACKEND / "test-results.xml"


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def step(command: list[str], log: Path) -> None:
    # A file, not a pipe: the server keeps its output open after pg_ctl returns.
    with open(log, "ab") as output:
        code = subprocess.run(
            command, stdin=subprocess.DEVNULL, stdout=output, stderr=output
        ).returncode
    if code:
        sys.exit(f"{Path(command[0]).name} failed:\n{log.read_text(errors='replace')}")


def main() -> int:
    # Jenkins must never report the results of an earlier build.
    RESULTS.unlink(missing_ok=True)
    password, port = secrets.token_urlsafe(24), free_port()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as name:
        folder = Path(name)
        data, log, password_file = folder / "data", folder / "log.txt", folder / "password"
        password_file.write_text(password)
        step(
            [program("initdb"), "-D", str(data), "-U", "postgres", "-A", "scram-sha-256",
             f"--pwfile={password_file}", "-E", "UTF8", "--locale=C"],
            log,
        )
        pg_ctl = program("pg_ctl")
        options = f"-p {port} -c listen_addresses=127.0.0.1"
        step(
            [pg_ctl, "-D", str(data), "-o", options, "-l", str(folder / "server.txt"), "-w", "start"],
            log,
        )
        try:
            # These take priority over anything in .env.
            environment = os.environ | {
                "DB_HOST": "127.0.0.1",
                "DB_PORT": str(port),
                "DB_NAME": "registration_test",
                "DB_USER": "postgres",
                "DB_PASSWORD": password,
            }
            subprocess.run([sys.executable, "create_db.py"], cwd=BACKEND, env=environment, check=True)
            return subprocess.run(
                [sys.executable, "-m", "pytest", "-v", f"--junitxml={RESULTS}"],
                cwd=BACKEND,
                env=environment,
            ).returncode
        finally:
            step([pg_ctl, "-D", str(data), "-m", "immediate", "-w", "stop"], log)


if __name__ == "__main__":
    sys.exit(main())
