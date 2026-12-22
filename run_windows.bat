```bat
@echo off
cd /d "%~dp0"

echo =====================================
echo  Intelligent Hotel Management System
echo =====================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    py -m venv .venv
    if errorlevel 1 (
        echo Failed to create virtual environment.
        echo Please make sure Python 3.10 or newer is installed.
        pause
        exit /b 1
    )
)

echo Installing required dependencies...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Dependency installation failed.
    pause
    exit /b 1
)

echo.
echo Starting application...
".venv\Scripts\python.exe" hotel_app\main.py

if errorlevel 1 (
    echo.
    echo Application exited with an error.
)

pause
```
