#!/usr/bin/env bash
set -euo pipefail
python -m venv .venv
# shellcheck source=/dev/null
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "Environment ready (virtualenv: .venv)"
