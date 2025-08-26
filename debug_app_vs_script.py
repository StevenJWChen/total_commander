#!/usr/bin/env python3

# Debug script to understand the difference between .app and direct launch

import os
import sys
from pathlib import Path
import tkinter as tk

def debug_environment():
    print("=== DEBUGGING TOTAL COMMANDER LAUNCH CONTEXT ===")
    print(f"Python executable: {sys.executable}")
    print(f"Python version: {sys.version}")
    print(f"Current working directory: {os.getcwd()}")
    print(f"Script location: {__file__}")
    print(f"Script directory: {Path(__file__).parent}")
    print()
    
    print("=== ENVIRONMENT VARIABLES ===")
    important_vars = ['PATH', 'PYTHONPATH', 'HOME', 'USER', 'DISPLAY']
    for var in important_vars:
        print(f"{var}: {os.environ.get(var, 'NOT SET')}")
    print()
    
    print("=== FILE SYSTEM ACCESS TEST ===")
    test_paths = [
        Path.cwd(),
        Path.home(),
        Path('/Users'),
        Path('/Applications'),
        Path(__file__).parent
    ]
    
    for path in test_paths:
        try:
            files = list(path.iterdir())
            print(f"✅ {path}: {len(files)} items")
        except PermissionError:
            print(f"❌ {path}: Permission denied")
        except Exception as e:
            print(f"❌ {path}: {e}")
    print()
    
    print("=== TKINTER TEST ===")
    try:
        root = tk.Tk()
        root.withdraw()  # Hide the window
        print("✅ tkinter initializes OK")
        root.destroy()
    except Exception as e:
        print(f"❌ tkinter error: {e}")
    print()
    
    print("=== TOTAL COMMANDER IMPORT TEST ===")
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        import total_commander
        print("✅ total_commander imports OK")
        
        # Test FilePane creation
        root = tk.Tk()
        root.withdraw()
        pane = total_commander.FilePane(root, 'test')
        print(f"✅ FilePane created, current path: {pane.current_path}")
        
        # Test directory reading
        items = list(pane.current_path.iterdir())
        print(f"✅ Can read directory: {len(items)} items")
        
        root.destroy()
        
    except Exception as e:
        print(f"❌ total_commander error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_environment()