@echo off
rem Starts the registration form. Works from any folder, or by double-clicking.
setlocal
cd /d "%~dp0"

if not exist "backend\.venv\Scripts\python.exe" goto :notready
if not exist "frontend\node_modules" goto :notready
if not exist "backend\.env" goto :notready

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
    echo Port 8000 is already in use, probably by a backend that is still running.
    echo Close that window or press Ctrl+C in it, then run start.bat again.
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
