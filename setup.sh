#!/usr/bin/env bash
set -euo pipefail
python -m venv .venv_test
source .venv_test/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo "Environment set up in .venv_test"
