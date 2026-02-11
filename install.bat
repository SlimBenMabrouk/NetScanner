@echo off
REM NetScanner Installation Script for Windows

echo ================================================================
echo          NetScanner Installation Script for Windows
echo ================================================================
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [WARNING] Not running as Administrator
    echo Some features may require administrator privileges
    echo Right-click this script and select "Run as administrator"
    echo.
    pause
)

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] Python not found!
    echo Please install Python 3.9 or higher from https://www.python.org/
    pause
    exit /b 1
)

REM Get Python version
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Found Python %PYTHON_VERSION%

REM Check if Npcap is installed
echo.
echo Checking for Npcap...
if exist "C:\Windows\System32\Npcap" (
    echo [OK] Npcap is installed
) else (
    echo [WARNING] Npcap not found
    echo Npcap is required for advanced scanning features
    echo Download from: https://npcap.com/#download
    echo.
    set /p CONTINUE="Continue without Npcap? (y/n): "
    if /i not "%CONTINUE%"=="y" exit /b 1
)

REM Create virtual environment
echo.
echo Creating virtual environment...
if exist venv (
    echo Virtual environment already exists
    set /p RECREATE="Remove and recreate? (y/n): "
    if /i "%RECREATE%"=="y" (
        rmdir /s /q venv
        python -m venv venv
    )
) else (
    python -m venv venv
)
echo [OK] Virtual environment created

REM Activate virtual environment and install dependencies
echo.
echo Installing dependencies...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if %errorLevel% neq 0 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed

REM Create directories
echo.
echo Creating directories...
if not exist results mkdir results
if not exist logs mkdir logs
if not exist scripts mkdir scripts
echo [OK] Directories created

REM Verify installation
echo.
echo Verifying installation...
python netscanner.py --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] Installation verification failed
    pause
    exit /b 1
)
echo [OK] NetScanner installed successfully

REM Print usage instructions
echo.
echo ================================================================
echo              Installation Complete!
echo ================================================================
echo.
echo To use NetScanner:
echo.
echo   1. Activate virtual environment:
echo      venv\Scripts\activate.bat
echo.
echo   2. Run scanner:
echo      python netscanner.py --help
echo.
echo   3. Example scan (as Administrator):
echo      python netscanner.py -sT -p 80,443 scanme.nmap.org
echo.
echo For more information, see:
echo   - README.md (full documentation)
echo   - QUICKSTART.md (quick start guide)
echo   - EXAMPLES.md (usage examples)
echo.
echo [WARNING] Remember: Only scan networks you own or have permission to test!
echo.
pause
