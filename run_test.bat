@echo off
SETLOCAL ENABLEDELAYEDEXPANSION

python -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\pip install -r requirements.txt

set EXIT_SUM=0
for %%f in (input_backup.py input.py) do (
  echo ---- Running: %%f
  .venv\Scripts\python %%f
  if ERRORLEVEL 1 (
    set EXIT_SUM=1
  )
)

exit /b %EXIT_SUM%