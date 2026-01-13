@echo off
if not exist .venv_test\Scripts\python.exe (
    python -m venv .venv_test
    .venv_test\Scripts\python.exe -m pip install --upgrade pip
    .venv_test\Scripts\pip.exe install -r requirements.txt
)
.venv_test\Scripts\python.exe auto_test.py
