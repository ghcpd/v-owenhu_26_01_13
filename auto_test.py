import os
import sys
import subprocess
import platform
import shutil
import venv
import datetime
from pathlib import Path

ROOT = Path(__file__).parent
VENV_DIR = ROOT / ".venv_test"
REQUIREMENTS = ROOT / "requirements.txt"
LOG_DIR = ROOT / "logs"
LOG_FILE = LOG_DIR / "test_run.log"

FILES_TO_TEST = ["input_backup.py", "input.py"]


def timestamp():
    return datetime.datetime.utcnow().isoformat() + "Z"


def ensure_venv():
    if VENV_DIR.exists() and (VENV_DIR / "pyvenv.cfg").exists():
        print("Using existing venv")
        return
    print("Creating venv at", VENV_DIR)
    venv.create(VENV_DIR, with_pip=True)
    python_exe = venv_python()
    print("Installing requirements")
    subprocess.check_call([str(python_exe), "-m", "pip", "install", "--upgrade", "pip"]) 
    subprocess.check_call([str(python_exe), "-m", "pip", "install", "-r", str(REQUIREMENTS)])


def venv_python():
    if platform.system() == "Windows":
        return VENV_DIR / "Scripts" / "python.exe"
    else:
        return VENV_DIR / "bin" / "python"


def write_log(entry: str):
    LOG_DIR.mkdir(exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry + "\n")


def run_file(python_exe: Path, file_path: Path, timeout: int = 30):
    cmd = [str(python_exe), str(file_path)]
    start_ts = timestamp()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        out = proc.stdout
        err = proc.stderr
        exit_code = proc.returncode
    except Exception as e:
        out = ""
        err = str(e)
        exit_code = -1

    entry = (
        f"[{start_ts}] FILE: {file_path.name}\n"
        f"COMMAND: {' '.join(cmd)}\n"
        f"EXIT_CODE: {exit_code}\n"
        f"STDOUT:\n{out}\n"
        f"STDERR:\n{err}\n"
    )
    write_log(entry)
    status = "TEST PASSED" if exit_code == 0 else "TEST FAILED"
    write_log(f"[{timestamp()}] {file_path.name} {status}\n---")
    return exit_code == 0


def main():
    # Detect environment
    system = platform.system()
    write_log(f"[{timestamp()}] auto_test started on {system}")

    try:
        ensure_venv()
    except Exception as e:
        write_log(f"[{timestamp()}] Failed to prepare venv: {e}")
        sys.exit(2)

    python_exe = venv_python()

    results = []
    for fname in FILES_TO_TEST:
        fpath = ROOT / fname
        if not fpath.exists():
            write_log(f"[{timestamp()}] File not found: {fname}")
            results.append(False)
            continue
        ok = run_file(python_exe, fpath)
        results.append(ok)

    overall_ok = all(results)
    final_line = f"[{timestamp()}] OVERALL_RESULT: {'TEST PASSED' if overall_ok else 'TEST FAILED'}"
    write_log(final_line)
    print(final_line)

    sys.exit(0 if overall_ok else 3)


if __name__ == '__main__':
    main()
