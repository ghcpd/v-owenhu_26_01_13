# Dependency Security Audit — input.py

## What I changed ✅
- Created a backup of the original file: `input_backup.py` (unchanged).
- Rewrote `input.py` to remove deprecated/unused dependencies and harden usage:
  - Removed the unused `rsa` import.
  - Replaced `distutils.util.strtobool` with a safe `_parse_bool` implementation.
  - Disabled insecure JWT decoding with `verify=False` and now require an explicit
    public key and explicit algorithms when verifying tokens.
  - Hardened HTTP calls with timeouts and status checks.

## Identified dependency issues (summary) ⚠️
- `rsa` (imported but unused): unnecessary dependency; increases attack surface and
  was only used to print its version.
- Unsafe JWT decoding: original code called `jwt.decode(..., verify=False)`, which
  bypasses signature verification and enables trivial token forgery.
- Use of `distutils.util.strtobool`: `distutils` is deprecated and may be removed
  in future Python releases.

Details and reasoning are included inline in the repository changes.

## Files added
- `input_backup.py` — original file (backup).
- `requirements.txt` — pinned dependency versions used for testing.
- `Dockerfile` — lightweight container to run the secured app.
- `setup.sh` — creates a `.venv` and installs pinned dependencies (POSIX).
- `run_test.sh` — runs `setup.sh` and executes both scripts (POSIX).
- `run_test.bat` — Windows batch file that creates a venv, installs deps and runs tests.
- `auto_test.py` — automatic test runner that detects platform, sets up the env,
  runs both `input_backup.py` and `input.py`, and writes detailed logs to `logs/test_run.log`.
- `logs/` — created at test time to hold `test_run.log`.

## How to reproduce (POSIX)
1. ./setup.sh
2. ./run_test.sh
3. Inspect `logs/test_run.log` after running `python auto_test.py` or the scripts.

## How to reproduce (Windows)
1. run `run_test.bat` from an Administrator or Developer PowerShell prompt.

## Using `auto_test.py`
- `python auto_test.py` will perform platform-appropriate setup and execution and
  append human-readable, timestamped logs to `logs/test_run.log`.

## Interpreting the logs
- Each block includes a UTC timestamp, the executed command, the command output,
  the exit code, and a final line `TEST PASSED` or `TEST FAILED` for each run.

---
If you want, I can pin different dependency versions, add CI checks, or further
harden JWT parsing (e.g., JWK discovery with caching).