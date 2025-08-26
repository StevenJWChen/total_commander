#!/usr/bin/env python3
"""
Simple launcher that ensures proper macOS GUI activation
"""

import sys
import subprocess
from pathlib import Path

def main():
    # Get the directory containing this script
    script_dir = Path(__file__).parent
    total_commander_path = script_dir / "total_commander.py"
    
    if not total_commander_path.exists():
        print("Error: total_commander.py not found!")
        return 1
    
    # Launch with proper process handling for macOS
    try:
        # Use subprocess to ensure proper GUI activation
        process = subprocess.Popen([
            sys.executable, 
            str(total_commander_path)
        ], cwd=str(script_dir))
        
        # Wait for the process to complete
        process.wait()
        return process.returncode
        
    except Exception as e:
        print(f"Error launching Total Commander: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())