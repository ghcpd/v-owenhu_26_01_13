#!/usr/bin/env bash
set -euo pipefail
./setup.sh
. .venv/bin/activate
python auto_test.py
