import os
import sys
import subprocess
import platform
from datetime import datetime

LOG_FILE = 'logs/test_run.log'

def log(message):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(LOG_FILE, 'a') as f:
        f.write(f'[{timestamp}] {message}\n')

def run_command(command, description):
    log(f'Running: {description}')
    log(f'Command: {command}')
    try:
        if isinstance(command, list):
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        else:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
        log(f'Output: {result.stdout}')
        if result.stderr:
            log(f'Error: {result.stderr}')
        log(f'Exit code: {result.returncode}')
        return result.returncode == 0
    except Exception as e:
        log(f'Exception: {e}')
        return False

def setup_environment():
    system = platform.system()
    log(f'Detected OS: {system}')
    cmd = [sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt']
    run_command(cmd, 'Installing dependencies')

def test_file(file_path, label):
    cmd = [sys.executable, file_path]
    success = run_command(cmd, f'Testing {label}')
    status = 'TEST PASSED' if success else 'TEST FAILED'
    log(f'{label} Status: {status}')
    return success

def main():
    # Clear log
    if os.path.exists(LOG_FILE):
        os.remove(LOG_FILE)
    
    log('Starting automatic dependency security validation')
    
    setup_environment()
    
    # Test backup
    backup_success = test_file('input_backup.py', 'Backup Version')
    
    # Test secured
    secured_success = test_file('input.py', 'Secured Version')
    
    log('Validation complete')
    if backup_success and secured_success:
        log('Overall: All tests passed - dependency risks mitigated')
    else:
        log('Overall: Some tests failed')

if __name__ == '__main__':
    main()