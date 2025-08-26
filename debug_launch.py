#!/usr/bin/env python3
"""
Debug launcher that shows exactly what's happening
"""

import sys
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import traceback

print("🔍 DEBUG: Starting Total Commander...")
print(f"Python version: {sys.version}")
print(f"Current directory: {Path.cwd()}")

# Test basic tkinter first
try:
    print("Testing basic tkinter...")
    root = tk.Tk()
    root.title("Debug Test")
    root.geometry("400x300")
    
    # Test basic tree
    tree = ttk.Treeview(root)
    tree.pack(fill=tk.BOTH, expand=True)
    
    # Add test items
    tree.insert('', 'end', text='Test Item 1')
    tree.insert('', 'end', text='Test Item 2')
    tree.insert('', 'end', text='Test Item 3')
    
    print("✅ Basic tree test successful")
    
    # Test directory reading
    home = Path.home()
    print(f"Reading home directory: {home}")
    items = list(home.iterdir())[:5]
    print(f"Found {len(items)} items:")
    for item in items:
        print(f"  - {item.name} ({'DIR' if item.is_dir() else 'FILE'})")
    
    # Add real items to tree
    for item in items:
        tree.insert('', 'end', text=item.name)
    
    print("✅ Directory reading test successful")
    print("\nIf you see a window with files listed, basic functionality works.")
    print("If window is empty, there's a fundamental issue.")
    print("Close this window to continue with full app test...")
    
    root.mainloop()
    
except Exception as e:
    print(f"❌ Basic test failed: {e}")
    traceback.print_exc()
    sys.exit(1)

print("\n🚀 Now testing full application...")

# Test the actual application
try:
    sys.path.insert(0, str(Path.cwd()))
    
    # Import and run the main application
    from total_commander import main
    print("✅ Import successful")
    main()
    
except Exception as e:
    print(f"❌ Application failed: {e}")
    traceback.print_exc()
    
print("\n📋 Debug complete.")