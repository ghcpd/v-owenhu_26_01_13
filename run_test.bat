@echo off
REM run_test.bat - Run dependency security tests (Windows)

setlocal enabledelayedexpansion
cd /d %~dp0

echo ================================
echo Running Dependency Security Tests
echo ================================

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found. Running setup.bat...
    call setup.bat
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Create logs directory
if not exist "logs" mkdir logs

echo.
echo Testing ORIGINAL (vulnerable) version: input_backup.py
echo ========================================================
echo Testing input_backup.py... >> logs\test_run.log
python auto_test.py test_backup 2>&1 | tee -a logs\test_run.log

echo.
echo Testing SECURED version: input.py
echo ==================================
echo Testing input.py... >> logs\test_run.log
python auto_test.py test_secured 2>&1 | tee -a logs\test_run.log

echo.
echo Full automated test report generated in logs\test_run.log

pause
