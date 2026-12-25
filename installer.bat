@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo  Timetable Generator 2.0 - Installer
echo ============================================
echo.

echo [1/4] Checking Python...
where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python not found. Install Python 3 from https://www.python.org/downloads/
    pause
    exit /b 1
)
python --version

echo.
echo [2/4] Checking requirements...
python -c "import mariadb" >nul 2>nul
if errorlevel 1 (
    echo Requirements missing. Installing from requirements.txt...
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install requirements.
        pause
        exit /b 1
    )
) else (
    echo Requirements already installed.
)

echo.
echo [3/4] Starting portable MariaDB...
call "%~dp0start_db.bat"
if errorlevel 1 (
    echo ERROR: Could not start the portable MariaDB server.
    pause
    exit /b 1
)

echo.
echo [4/4] Creating database...
python clear.py
if errorlevel 1 (
    echo ERROR: Database setup failed.
    pause
    exit /b 1
)

echo.
echo ============================================
echo  Done.
echo  Next time: run start_db.bat, then python app.py
echo ============================================
pause
