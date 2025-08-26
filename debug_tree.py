#!/usr/bin/env python3
"""
Debug script to test the tree view functionality
"""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
import datetime

def create_test_window():
    root = tk.Tk()
    root.title("Debug: Tree View Test")
    root.geometry("800x600")
    
    print("Creating test window...")
    
    # Create a notebook (tabbed interface)
    notebook = ttk.Notebook(root)
    notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # Create main tab
    main_frame = ttk.Frame(notebook)
    notebook.add(main_frame, text="Test Tab")
    
    # Create path entry
    path_var = tk.StringVar(value=str(Path.home()))
    path_entry = ttk.Entry(main_frame, textvariable=path_var)
    path_entry.pack(fill=tk.X, padx=5, pady=5)
    
    # Create tree in a frame with scrollbar
    tree_frame = ttk.Frame(main_frame)
    tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    # Create tree with columns
    tree = ttk.Treeview(tree_frame, columns=('size', 'modified'), show='tree headings')
    tree.heading('#0', text='Name')
    tree.heading('size', text='Size')
    tree.heading('modified', text='Modified')
    
    tree.column('#0', width=200)
    tree.column('size', width=100)
    tree.column('modified', width=150)
    
    # Create scrollbar
    scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # Function to populate tree
    def populate_tree():
        print("Populating tree...")
        tree.delete(*tree.get_children())
        
        try:
            current_path = Path(path_var.get()).expanduser().resolve()
            print(f"Reading directory: {current_path}")
            
            # Add parent directory
            if current_path.parent != current_path:
                tree.insert('', 'end', text='..', values=('<DIR>', ''))
            
            # Add files and directories
            items = []
            for item in current_path.iterdir():
                try:
                    stat = item.stat()
                    if item.is_file():
                        size = f"{stat.st_size:,} bytes"
                    else:
                        size = '<DIR>'
                    
                    modified = datetime.datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
                    items.append((item.name, size, modified, item.is_dir()))
                except (OSError, PermissionError):
                    items.append((item.name, '<N/A>', '<N/A>', item.is_dir()))
            
            # Sort items (directories first)
            items.sort(key=lambda x: (not x[3], x[0].lower()))
            
            # Insert items into tree
            for name, size, modified, is_dir in items:
                tree.insert('', 'end', text=name, values=(size, modified))
            
            print(f"Added {len(items)} items to tree")
            
        except Exception as e:
            print(f"Error populating tree: {e}")
            tree.insert('', 'end', text=f"Error: {e}", values=('', ''))
    
    # Populate initially
    populate_tree()
    
    # Add refresh button
    refresh_btn = ttk.Button(main_frame, text="Refresh", command=populate_tree)
    refresh_btn.pack(pady=5)
    
    # Bind path entry change
    path_entry.bind('<Return>', lambda e: populate_tree())
    
    print("Test window ready. Check if files are visible.")
    root.mainloop()

if __name__ == "__main__":
    create_test_window()