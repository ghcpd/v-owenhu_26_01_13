#!/usr/bin/env python3
"""Automatic dependency test runner.

- Detects the platform and runs the appropriate setup script to create a venv
  and install pinned dependencies.
- Runs both input_backup.py and input.py using the virtualenv's python.
- Writes pretty logs to logs/test_run.log including timestamps, commands,
  outputs, exit codes and final TEST PASSED / TEST FAILED status lines.
"""
import os
import sys
import subprocess
from datetime import datetime

LOG_PATH = os.path.join("logs", "test_run.log")
VENV_DIR = ".venv"

os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)


def _timestamp() -> str:
    return datetime.utcnow().isoformat() + "Z"


def _write_log(entry: str) -> None:
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(entry + "\n")


def _run(cmd: list[str], env=None, capture_output=True) -> tuple[int, str]:
    proc = subprocess.run(cmd, capture_output=capture_output, text=True, env=env)
    out = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode, out


def main() -> int:
    platform = sys.platform
    _write_log(f"{_timestamp()} - auto_test started on platform: {platform}")

    # Run setup script appropriate for the platform
    if platform.startswith("win"):
        setup_cmd = ["cmd", "/c", "run_test.bat"]
        # On Windows the bundled batch will both setup and run the two scripts.
        rc, out = _run(setup_cmd)
        _write_log(f"{_timestamp()} | run: {' '.join(setup_cmd)}")
        _write_log(out.strip())
        _write_log(f"Exit code: {rc}")
        final = "TEST PASSED" if rc == 0 else "TEST FAILED"
        _write_log(f"{_timestamp()} - {final} ({'run_test.bat'})")
        return rc

    # POSIX flow: run setup.sh then run the two python files using .venv
    setup_cmd = ["bash", "setup.sh"]
    rc, out = _run(setup_cmd)
    _write_log(f"{_timestamp()} | run: {' '.join(setup_cmd)}")
    _write_log(out.strip())
    _write_log(f"Exit code: {rc}")

    if rc != 0:
        _write_log(f"{_timestamp()} - TEST FAILED (setup.sh failed)")
        return rc

    # determine venv python
    if os.path.isdir(VENV_DIR):
        py = os.path.join(VENV_DIR, "bin", "python")
    else:
        _write_log(f"{_timestamp()} - TEST FAILED (.venv not found)")
        return 2

    overall_rc = 0
    for fname in ["input_backup.py", "input.py"]:
        cmd = [py, fname]
        _write_log(f"{_timestamp()} | run: {' '.join(cmd)}")
        rc, out = _run(cmd)
        _write_log(out.strip())
        _write_log(f"Exit code: {rc}")
        final = "TEST PASSED" if rc == 0 else "TEST FAILED"
        _write_log(f"{_timestamp()} - {final} ({fname})")
        if rc != 0:
            overall_rc = rc

    return overall_rc


if __name__ == "__main__":
    sys.exit(main())