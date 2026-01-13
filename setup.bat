@echo off
REM setup.bat - Environment setup script for Windows

setlocal enabledelayedexpansion
cd /d %~dp0

echo ================================
echo Setting up secure environment...
echo ================================

REM Create virtual environment
if not exist "venv\" (
    echo Creating Python virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error creating virtual environment
        exit /b 1
    )
)

REM Activate virtual environment
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Error activating virtual environment
    exit /b 1
)

REM Upgrade pip, setuptools, wheel
echo Upgrading pip and build tools...
python -m pip install --upgrade pip setuptools wheel
if errorlevel 1 (
    echo Error upgrading pip
    exit /b 1
)

REM Install dependencies
echo Installing dependencies from requirements.txt...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error installing dependencies
    exit /b 1
)

REM Create logs directory
if not exist "logs" mkdir logs

echo ================================
echo Setup complete!
echo Environment ready. To activate:
echo   venv\Scripts\activate.bat
echo ================================
