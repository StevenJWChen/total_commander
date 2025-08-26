#!/usr/bin/env python3
"""
Minimal test to identify the exact problem
"""

import tkinter as tk
from tkinter import ttk
from pathlib import Path

class MinimalFileManager:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Minimal Test - File Manager")
        self.root.geometry("800x600")
        
        # Create paned window
        paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left pane
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=1)
        
        # Right pane  
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=1)
        
        # Create trees
        self.create_pane(left_frame, "LEFT")
        self.create_pane(right_frame, "RIGHT")
        
        print("✅ Minimal file manager created")
        self.root.mainloop()
    
    def create_pane(self, parent, label):
        # Label
        ttk.Label(parent, text=f"{label} PANE", font=('Arial', 12, 'bold')).pack(pady=5)
        
        # Path display
        path_var = tk.StringVar(value=str(Path.home()))
        ttk.Entry(parent, textvariable=path_var, state='readonly').pack(fill=tk.X, padx=5, pady=2)
        
        # Tree with scrollbar
        tree_frame = ttk.Frame(parent)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        tree = ttk.Treeview(tree_frame, columns=('size',), show='tree headings')
        tree.heading('#0', text='Name')
        tree.heading('size', text='Size')
        tree.column('#0', width=200)
        tree.column('size', width=100)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate with files
        self.populate_tree(tree, Path.home())
        
        print(f"✅ {label} pane created and populated")
    
    def populate_tree(self, tree, path):
        try:
            print(f"📁 Populating tree with: {path}")
            
            # Clear existing
            for item in tree.get_children():
                tree.delete(item)
            
            # Add parent
            if path.parent != path:
                tree.insert('', 'end', text='..', values=('<DIR>',))
            
            # Read directory
            items = []
            for item in path.iterdir():
                if item.name.startswith('.'):
                    continue  # Skip hidden files for clarity
                try:
                    if item.is_dir():
                        items.append((item.name, '<DIR>', True))
                    else:
                        size = f"{item.stat().st_size:,} B"
                        items.append((item.name, size, False))
                except (OSError, PermissionError):
                    items.append((item.name, '<N/A>', item.is_dir()))
            
            # Sort: directories first
            items.sort(key=lambda x: (not x[2], x[0].lower()))
            
            # Add to tree
            added_count = 0
            for name, size, is_dir in items:
                tree.insert('', 'end', text=name, values=(size,))
                added_count += 1
            
            print(f"✅ Added {added_count} items to tree")
            
            if added_count == 0:
                tree.insert('', 'end', text='<No files found>', values=('',))
                print("⚠️  No files found in directory")
            
        except Exception as e:
            print(f"❌ Error populating tree: {e}")
            tree.insert('', 'end', text=f'Error: {e}', values=('',))

if __name__ == "__main__":
    print("🚀 Starting minimal file manager test...")
    MinimalFileManager()