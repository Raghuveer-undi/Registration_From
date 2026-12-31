"""Runs the backend and the frontend together in one window. Used by start.bat."""

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    servers = {
        "backend": subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--port", "8000"],
            cwd=ROOT / "backend",
        ),
        "frontend": subprocess.Popen(
            ["node", "node_modules/vite/bin/vite.js", *sys.argv[1:]], cwd=ROOT / "frontend"
        ),
    }
    try:
        while True:
            for name, server in servers.items():
                if server.poll() is not None:
                    print(f"\nThe {name} stopped, so the form was closed. See the messages above.")
                    return 1
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping the registration form.")
        return 0
    finally:
        # Neither server may outlive the other, or its port stays in use.
        for server in servers.values():
            if server.poll() is None:
                server.terminate()
        for server in servers.values():
            server.wait()


if __name__ == "__main__":
    sys.exit(main())
