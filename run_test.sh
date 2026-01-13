#!/usr/bin/env bash
set -euo pipefail
if [ ! -d ".venv_test" ]; then
  ./setup.sh
fi
source .venv_test/bin/activate
python auto_test.py
