"""Puts the tested build on the live site at http://localhost:8100. Used by Jenkins.

python deploy.py --setup   Once per computer: saves the database settings for the live site.
python deploy.py           Installs this build and restarts the live site.

If the new version does not start, the previous one is started again and the build fails.
"""

import hashlib
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from dotenv import dotenv_values

BACKEND = Path(__file__).resolve().parent
DIST = BACKEND.parent / "frontend" / "dist"
LIVE = Path(os.getenv("DEPLOY_DIR") or Path(os.environ["ProgramData"]) / "RegistrationForm")
PORT = int(os.getenv("DEPLOY_PORT") or 8100)
URL = f"http://localhost:{PORT}"
RELEASES, PACKAGES = LIVE / "releases", LIVE / "packages"
SETTINGS, CURRENT = LIVE / ".env", LIVE / "current.txt"
KEEP = 3


def setup() -> None:
    source = BACKEND / ".env"
    if not source.exists():
        sys.exit("backend\\.env is missing. Finish 'Set up once' in README.md first.")
    LIVE.mkdir(parents=True, exist_ok=True)
    # Only this Windows user, administrators and the system (Jenkins) may read the password.
    owner = f"{os.environ['USERDOMAIN']}\\{os.environ['USERNAME']}"
    allowed = [f"{who}:(OI)(CI)F" for who in (owner, "*S-1-5-18", "*S-1-5-32-544")]
    subprocess.run(
        ["icacls", str(LIVE), "/inheritance:r", "/grant:r", *allowed],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    shutil.copyfile(source, SETTINGS)
    print(f"Ready. Jenkins can now deploy to {LIVE}")


def install_packages() -> str:
    """Installs the backend packages, or reuses them if requirements.txt is unchanged."""
    requirements = BACKEND / "requirements.txt"
    key = sys.version.encode() + requirements.read_bytes()
    folder = PACKAGES / hashlib.sha256(key).hexdigest()[:16]
    finished = folder / "finished"
    if not finished.exists():
        subprocess.run([sys.executable, "-m", "venv", "--clear", str(folder)], check=True)
        subprocess.run(
            [str(folder / "Scripts" / "python.exe"), "-m", "pip", "install",
             "--disable-pip-version-check", "-q", "-r", str(requirements)],
            check=True,
        )
        finished.touch()
    return folder.name


def install() -> Path:
    release = RELEASES / f"{os.getenv('BUILD_NUMBER', 'manual')}-{time.strftime('%Y%m%d-%H%M%S')}"
    shutil.copytree(BACKEND / "app", release / "app", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(DIST, release / "frontend")
    (release / "packages.txt").write_text(install_packages())
    return release


def port_in_use() -> bool:
    with socket.socket() as probe:
        probe.settimeout(1)
        return probe.connect_ex(("127.0.0.1", PORT)) == 0


def stop() -> None:
    # Only programs started from the live site's folder, never anything else on the computer.
    script = (
        "Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -and"
        " $_.ExecutablePath.StartsWith($env:LIVE_PACKAGES, 'OrdinalIgnoreCase') }"
        " | ForEach-Object { taskkill /PID $_.ProcessId /T /F | Out-Null }"
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
        env=os.environ | {"LIVE_PACKAGES": f"{PACKAGES}\\"},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    for _ in range(20):
        if not port_in_use():
            return
        time.sleep(0.5)
    sys.exit(f"Port {PORT} is used by another program, so the live site cannot start.")


def answers(path: str) -> int | None:
    try:
        with urllib.request.urlopen(URL + path, timeout=5) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except OSError:
        return None


def start(release: Path) -> bool:
    # Jenkins ends everything a build started, except programs marked like this.
    environment = os.environ | {"JENKINS_NODE_COOKIE": "dontKillMe", "BUILD_ID": "dontKillMe"}
    environment |= {key: value for key, value in dotenv_values(SETTINGS).items() if value}
    environment |= {"APP_URL": URL, "FRONTEND_DIR": str(release / "frontend")}
    python = PACKAGES / (release / "packages.txt").read_text() / "Scripts" / "python.exe"
    with open(release / "live.log", "ab") as log:
        server = subprocess.Popen(
            [str(python), "-m", "uvicorn", "app.live:app",
             "--host", "127.0.0.1", "--port", str(PORT)],
            cwd=release,
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=log,
            creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP,
        )
    for _ in range(40):
        if server.poll() is not None:
            return False
        # 401 means the API reached the database and nobody is signed in.
        if answers("/api/auth/me") == 401 and answers("/") == 200:
            return True
        time.sleep(0.5)
    return False


def deploy() -> None:
    if not SETTINGS.exists():
        sys.exit("The live site is not set up. Run once: backend\\.venv\\Scripts\\python backend\\deploy.py --setup")
    if not (DIST / "index.html").exists():
        sys.exit("The frontend is not built. Run npm run build first.")
    previous = RELEASES / CURRENT.read_text().strip() if CURRENT.exists() else None
    release = install()
    stop()
    if not start(release):
        print((release / "live.log").read_text(errors="replace")[-3000:])
        stop()
        restored = previous and previous.exists() and start(previous)
        sys.exit(
            "The new version did not start. "
            + ("The previous version is live again." if restored else "The live site is down.")
        )
    CURRENT.write_text(release.name)
    for old in sorted(RELEASES.iterdir(), key=lambda folder: folder.stat().st_ctime)[:-KEEP]:
        if old != release:
            shutil.rmtree(old, ignore_errors=True)
    used = {file.read_text() for file in RELEASES.glob("*/packages.txt")}
    for folder in PACKAGES.iterdir():
        if folder.name not in used:
            shutil.rmtree(folder, ignore_errors=True)
    print(f"Version {release.name} is live at {URL}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--setup"]:
        setup()
    elif not sys.argv[1:]:
        deploy()
    else:
        sys.exit(__doc__)
