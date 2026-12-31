"""Asks for the PostgreSQL password and saves it in .env only if it works."""

import re
import sys
from getpass import getpass
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError

from app.database import database_url

ENV_FILE = Path(__file__).resolve().parent / ".env"


def with_password(content: str, password: str) -> str:
    escaped = password.replace("\\", "\\\\").replace("'", "\\'")
    line = f"DB_PASSWORD='{escaped}'"
    content, count = re.subn(r"(?m)^DB_PASSWORD=.*$", lambda _match: line, content)
    return content if count else f"{content.rstrip()}\n{line}\n"


def main() -> None:
    url = database_url("postgres")
    password = getpass(f"PostgreSQL password for user {url.username} (typing stays hidden): ")
    if not password:
        sys.exit("No password entered. Nothing was changed.")
    try:
        create_engine(url.set(password=password)).connect().close()
    except OperationalError as error:
        if "password authentication failed" in str(error):
            sys.exit("PostgreSQL rejected that password. Nothing was changed.")
        sys.exit(f"Could not connect to PostgreSQL. Nothing was changed.\n{error.orig}")
    source = ENV_FILE if ENV_FILE.exists() else ENV_FILE.with_name(".env.example")
    ENV_FILE.write_text(
        with_password(source.read_text(encoding="utf-8-sig"), password), encoding="utf-8"
    )
    print("Password accepted and saved in backend\\.env. You can run start.bat now.")


if __name__ == "__main__":
    main()
