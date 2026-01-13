#!/bin/bash
# run_test.sh - Run dependency security tests (Linux/macOS)

set -e

echo "================================"
echo "Running Dependency Security Tests"
echo "================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup.sh..."
    bash setup.sh
fi

# Activate virtual environment
source venv/bin/activate

# Create logs directory
mkdir -p logs

echo ""
echo "Testing ORIGINAL (vulnerable) version: input_backup.py"
echo "========================================================"
echo "Testing input_backup.py..." | tee -a logs/test_run.log
python auto_test.py test_backup 2>&1 | tee -a logs/test_run.log

echo ""
echo "Testing SECURED version: input.py"
echo "=================================="
echo "Testing input.py..." | tee -a logs/test_run.log
python auto_test.py test_secured 2>&1 | tee -a logs/test_run.log

echo ""
echo "Full automated test report generated in logs/test_run.log"
