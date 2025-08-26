#!/usr/bin/env python3
"""
Debug version of Total Commander with extensive logging
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path
import datetime
import json

class DebugFilePane:
    def __init__(self, parent, side, font_size=10):
        print(f"🔧 Creating FilePane: {side}")
        
        self.parent = parent
        self.side = side
        self.current_path = Path.home()
        self.font_size = font_size
        
        print(f"📁 Initial path: {self.current_path}")
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        print(f"✅ Frame created for {side}")
        
        # Path entry
        self.path_var = tk.StringVar(value=str(self.current_path))
        self.path_entry = ttk.Entry(self.frame, textvariable=self.path_var)
        self.path_entry.pack(fill=tk.X, padx=5, pady=2)
        print(f"✅ Path entry created for {side}")
        
        # Tree container
        tree_container = ttk.Frame(self.frame)
        tree_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        print(f"✅ Tree container created for {side}")
        
        # Create tree
        self.tree = ttk.Treeview(tree_container, columns=('size', 'modified'), show='tree headings')
        self.tree.heading('#0', text='Name')
        self.tree.heading('size', text='Size')  
        self.tree.heading('modified', text='Modified')
        
        self.tree.column('#0', width=200)
        self.tree.column('size', width=100)
        self.tree.column('modified', width=120)
        print(f"✅ Tree created for {side}")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        print(f"✅ Tree packed for {side}")
        
        # Bind events
        self.tree.bind('<Double-Button-1>', self.on_double_click)
        
        # IMPORTANT: Initial population
        print(f"🔄 Starting initial refresh for {side}...")
        self.refresh_list()
        
    def refresh_list(self):
        print(f"🔄 Refreshing {self.side} pane...")
        print(f"📁 Current path: {self.current_path}")
        
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        print(f"🧹 Cleared existing items for {self.side}")
        
        # Update path display
        self.path_var.set(str(self.current_path))
        
        try:
            if not self.current_path.exists():
                print(f"❌ Path doesn't exist: {self.current_path}")
                self.tree.insert('', 'end', text="Path not found", values=('', ''))
                return
                
            if not self.current_path.is_dir():
                print(f"❌ Path is not a directory: {self.current_path}")
                self.tree.insert('', 'end', text="Not a directory", values=('', ''))
                return
            
            # Add parent directory
            if self.current_path.parent != self.current_path:
                self.tree.insert('', 'end', text='..', values=('<DIR>', ''))
                print(f"✅ Added parent directory entry for {self.side}")
            
            # Read directory contents
            items = []
            item_count = 0
            
            for item in self.current_path.iterdir():
                try:
                    if item.name.startswith('.'):
                        continue  # Skip hidden files for cleaner display
                        
                    stat = item.stat()
                    if item.is_file():
                        size = f"{stat.st_size:,} B"
                    else:
                        size = '<DIR>'
                    
                    modified = datetime.datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
                    items.append((item.name, size, modified, item.is_dir()))
                    item_count += 1
                    
                except (OSError, PermissionError) as e:
                    print(f"⚠️  Cannot access {item.name}: {e}")
                    items.append((item.name, '<N/A>', '<N/A>', False))
            
            print(f"📊 Found {len(items)} items in {self.current_path}")
            
            # Sort items (directories first)
            items.sort(key=lambda x: (not x[3], x[0].lower()))
            
            # Add items to tree
            added_count = 0
            for name, size, modified, is_dir in items:
                self.tree.insert('', 'end', text=name, values=(size, modified))
                added_count += 1
            
            print(f"✅ Added {added_count} items to {self.side} tree")
            
            if added_count == 0:
                self.tree.insert('', 'end', text="<Empty directory>", values=('', ''))
                print(f"📝 Directory is empty: {self.current_path}")
            
            # Verify tree has items
            tree_children = self.tree.get_children()
            print(f"🔍 Tree now has {len(tree_children)} total children")
            
        except PermissionError as e:
            print(f"❌ Permission denied: {e}")
            self.tree.insert('', 'end', text="Permission denied", values=('', ''))
        except Exception as e:
            print(f"❌ Error refreshing {self.side}: {e}")
            import traceback
            traceback.print_exc()
            self.tree.insert('', 'end', text=f"Error: {e}", values=('', ''))
    
    def on_double_click(self, event=None):
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        name = item['text']
        
        if name == '..':
            self.current_path = self.current_path.parent
            print(f"📂 Going up to: {self.current_path}")
            self.refresh_list()
        elif name not in ['<Empty directory>', 'Permission denied'] and not name.startswith('Error:'):
            target_path = self.current_path / name
            if target_path.is_dir():
                self.current_path = target_path
                print(f"📂 Entering: {self.current_path}")
                self.refresh_list()

class DebugTotalCommander:
    def __init__(self, root):
        print("🚀 Initializing Debug Total Commander...")
        
        self.root = root
        self.root.title("Total Commander Clone - DEBUG")
        self.root.geometry("1000x600")
        
        # Create main paned window
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        paned = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)
        
        print("✅ Main window structure created")
        
        # Create panes
        print("🔧 Creating left pane...")
        self.left_pane = DebugFilePane(paned, 'LEFT')
        paned.add(self.left_pane.frame, weight=1)
        
        print("🔧 Creating right pane...")
        self.right_pane = DebugFilePane(paned, 'RIGHT')  
        paned.add(self.right_pane.frame, weight=1)
        
        print("✅ Both panes created and added to window")
        
        # Add status label
        status_frame = ttk.Frame(root)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=5)
        
        ttk.Label(status_frame, text="DEBUG MODE - Check console for detailed information").pack()
        
        print("🎉 Debug Total Commander initialization complete!")

def main():
    print("=" * 60)
    print("🚀 TOTAL COMMANDER CLONE - DEBUG VERSION")
    print("=" * 60)
    
    root = tk.Tk()
    app = DebugTotalCommander(root)
    
    print("🖥️  GUI created, starting main loop...")
    print("👁️  Watch this console for debug information!")
    print("=" * 60)
    
    root.mainloop()
    print("🏁 Application closed.")

if __name__ == "__main__":
    main()