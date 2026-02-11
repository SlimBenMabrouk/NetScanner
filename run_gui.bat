@echo off
REM NetScanner GUI Launcher for Windows

echo ================================================================
echo          NetScanner - Graphical Interface Launcher
echo ================================================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] Python not found!
    echo Please install Python 3.9+ from https://www.python.org/
    pause
    exit /b 1
)

REM Check if dependencies are installed
python -c "import scapy" >nul 2>&1
if %errorLevel% neq 0 (
    echo Installing dependencies...
    pip install -r requirements.txt
    if %errorLevel% neq 0 (
        echo [ERROR] Failed to install dependencies
        pause
        exit /b 1
    )
)

echo Starting NetScanner GUI...
echo.
python netscanner_gui.py

pause
