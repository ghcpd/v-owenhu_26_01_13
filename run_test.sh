#!/usr/bin/env bash
set -euo pipefail

# Prepare environment and run the two scripts using the created virtualenv.
./setup.sh

PY=.venv/bin/python

EXIT_SUM=0

for f in input_backup.py input.py; do
  echo "---- Running: $f"
  $PY "$f"
  CODE=$?
  echo "Exit code: $CODE"
  if [ $CODE -ne 0 ]; then
    EXIT_SUM=1
  fi
done

exit $EXIT_SUM