@echo off
rem Starts the registration form. Works from any folder, or by double-clicking.
setlocal
cd /d "%~dp0"

if not exist "backend\.venv\Scripts\python.exe" goto :notready
if not exist "frontend\node_modules" goto :notready
if not exist "backend\.env" goto :notready

rem 401 from the login check, through the website, means both servers are up.
curl.exe -s -m 5 -o nul -w "%%{http_code}" http://localhost:5173/api/auth/me 2>nul | findstr /x "401" >nul
if not errorlevel 1 (
    echo The site is already running. Opening http://localhost:5173
    start "" http://localhost:5173
    exit /b 0
)

echo Checking the database...
backend\.venv\Scripts\python.exe backend\local_db.py start && backend\.venv\Scripts\python.exe backend\create_db.py
if errorlevel 1 (
    echo.
    echo Could not connect to PostgreSQL. Check that it is running and that
    echo the settings in backend\.env are correct. To change the password, run:
    echo   backend\.venv\Scripts\python backend\set_password.py
    pause
    exit /b 1
)

backend\.venv\Scripts\python.exe -c "import socket; socket.socket().bind(('127.0.0.1', 8000))" 2>nul
if errorlevel 1 (
    echo.
    echo Port 8000 is in use, but the site is not answering. Close the window it was
    echo started in, or restart the computer, then run start.bat again.
    pause
    exit /b 1
)

echo Opening http://localhost:5173 - keep this window open. Press Ctrl+C to stop.
backend\.venv\Scripts\python.exe run.py --open
if errorlevel 1 pause
exit /b

:notready
echo Setup is not finished. Follow "Set up once" in README.md.
pause
exit /b 1
