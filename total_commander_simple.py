#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import os
import shutil
import subprocess
import platform
from pathlib import Path
import datetime
import threading
import fnmatch
import json
import urllib.parse

class FilePane:
    def __init__(self, parent, side, font_size=10):
        self.parent = parent
        self.side = side
        self.current_path = Path.home()
        self.sort_column = 'name'
        self.sort_reverse = False
        self.view_mode = 'detailed'
        self.font_size = font_size
        self.filter_text = ""
        self.filter_active = False
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        
        # Create path entry at top
        self.path_var = tk.StringVar()
        self.path_var.set(str(self.current_path))
        
        self.path_entry = ttk.Entry(self.frame, textvariable=self.path_var, font=('Monaco', self.font_size))
        self.path_entry.pack(fill=tk.X, padx=5, pady=2)
        self.path_entry.bind('<Return>', self.navigate_to_path)
        
        # Create quick filter entry (initially hidden)
        self.filter_var = tk.StringVar()
        self.filter_entry = ttk.Entry(self.frame, textvariable=self.filter_var, font=('Monaco', self.font_size))
        self.filter_entry.bind('<Return>', self.apply_filter)
        self.filter_entry.bind('<Escape>', self.hide_filter)
        self.filter_var.trace('w', self.on_filter_change)
        
        # Create toolbar
        toolbar_frame = ttk.Frame(self.frame)
        toolbar_frame.pack(fill=tk.X, padx=5, pady=1)
        
        view_btn = ttk.Button(toolbar_frame, text="Brief", command=self.toggle_view_mode, width=8)
        view_btn.pack(side=tk.LEFT, padx=2)
        
        sort_label = ttk.Label(toolbar_frame, text="Sort:")
        sort_label.pack(side=tk.LEFT, padx=(10, 2))
        
        self.sort_var = tk.StringVar(value="Name")
        sort_combo = ttk.Combobox(toolbar_frame, textvariable=self.sort_var, values=["Name", "Size", "Date"], width=8, state="readonly")
        sort_combo.pack(side=tk.LEFT, padx=2)
        sort_combo.bind('<<ComboboxSelected>>', self.change_sort)
        
        # Create tree view with scrollbar in a frame
        tree_frame = ttk.Frame(self.frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)
        
        # Create tree view
        self.tree = ttk.Treeview(tree_frame, columns=('size', 'modified'), show='tree headings')
        self.tree.heading('#0', text='Name', command=lambda: self.sort_by('name'))
        self.tree.heading('size', text='Size', command=lambda: self.sort_by('size'))
        self.tree.heading('modified', text='Modified', command=lambda: self.sort_by('modified'))
        
        self.tree.column('#0', width=200)
        self.tree.column('size', width=80)
        self.tree.column('modified', width=120)
        
        # Configure tree font using style
        self.style = ttk.Style()
        self.tree_font = ('Arial', self.font_size)
        style_name = f"Custom.{self.side}.Treeview"
        self.style.configure(style_name, font=self.tree_font)
        self.tree.configure(style=style_name)
        
        # Create scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack tree and scrollbar
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind events
        self.tree.bind('<Double-Button-1>', self.on_double_click)
        self.tree.bind('<Return>', self.on_double_click)
        self.tree.bind('<BackSpace>', self.go_up)
        
        # Initial refresh
        self.refresh_list()
    
    def navigate_to_path(self, event=None):
        try:
            new_path = Path(self.path_var.get()).expanduser().resolve()
            if new_path.exists() and new_path.is_dir():
                self.current_path = new_path
                self.refresh_list()
        except Exception as e:
            messagebox.showerror("Error", f"Cannot navigate to path: {e}")
    
    def refresh_list(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Update path display
        self.path_var.set(str(self.current_path))
        
        # Add parent directory entry
        if self.current_path.parent != self.current_path:
            self.tree.insert('', 'end', text='..', values=('', ''), tags=('parent',))
        
        try:
            items = []
            print(f"Reading directory: {self.current_path}")  # Debug
            
            # Read directory contents
            for item in self.current_path.iterdir():
                try:
                    stat = item.stat()
                    size = self.format_size(stat.st_size) if item.is_file() else '<DIR>'
                    modified = datetime.datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
                    raw_size = stat.st_size if item.is_file() else -1
                    raw_date = stat.st_mtime
                    items.append((item.name, size, modified, item.is_dir(), raw_size, raw_date))
                except (OSError, PermissionError):
                    items.append((item.name, '<N/A>', '<N/A>', item.is_dir(), 0, 0))
            
            # Sort items
            items = self.sort_items(items)
            
            # Apply filter if active
            if self.filter_text:
                filtered_items = []
                for item in items:
                    name, size, modified, is_dir, raw_size, raw_date = item
                    if self.filter_text.lower() in name.lower():
                        filtered_items.append(item)
                items = filtered_items
            
            # Populate tree view
            print(f"Adding {len(items)} items to tree")  # Debug
            for name, size, modified, is_dir, raw_size, raw_date in items:
                tags = ('directory',) if is_dir else ('file',)
                self.tree.insert('', 'end', text=name, values=(size, modified), tags=tags)
            
            print("Tree populated successfully")  # Debug
                
        except PermissionError:
            messagebox.showerror("Error", "Permission denied accessing directory")
            self.tree.insert('', 'end', text="Permission denied", values=('', ''))
        except Exception as e:
            print(f"Error in refresh_list: {e}")  # Debug
            messagebox.showerror("Error", f"Cannot read directory: {e}")
            self.tree.insert('', 'end', text=f"Error: {e}", values=('', ''))
    
    def format_size(self, size):
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024:
                return f"{size:.1f} {unit}" if unit != 'B' else f"{size} {unit}"
            size /= 1024
        return f"{size:.1f} PB"
    
    def sort_items(self, items):
        if self.sort_column == 'name':
            return sorted(items, key=lambda x: (not x[3], x[0].lower()), reverse=self.sort_reverse)
        elif self.sort_column == 'size':
            return sorted(items, key=lambda x: (not x[3], x[4]), reverse=self.sort_reverse)
        elif self.sort_column == 'modified':
            return sorted(items, key=lambda x: (not x[3], x[5]), reverse=self.sort_reverse)
        else:
            return sorted(items, key=lambda x: (not x[3], x[0].lower()), reverse=self.sort_reverse)
    
    def sort_by(self, column):
        if self.sort_column == column:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_column = column
            self.sort_reverse = False
        self.refresh_list()
    
    def change_sort(self, event=None):
        sort_map = {"Name": "name", "Size": "size", "Date": "modified"}
        self.sort_column = sort_map.get(self.sort_var.get(), "name")
        self.sort_reverse = False
        self.refresh_list()
    
    def toggle_view_mode(self):
        self.view_mode = 'brief' if self.view_mode == 'detailed' else 'detailed'
        # Update button text
        for widget in self.frame.winfo_children():
            if isinstance(widget, ttk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, ttk.Button) and child.cget('text') in ['Brief', 'Detailed']:
                        child.configure(text="Detailed" if self.view_mode == 'brief' else "Brief")
        self.refresh_list()
    
    def on_double_click(self, event=None):
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        name = item['text']
        
        if name == '..':
            self.go_up()
        else:
            target_path = self.current_path / name
            if target_path.is_dir():
                self.current_path = target_path
                self.refresh_list()
            else:
                self.open_file(target_path)
    
    def go_up(self, event=None):
        if self.current_path.parent != self.current_path:
            self.current_path = self.current_path.parent
            self.refresh_list()
    
    def open_file(self, file_path):
        try:
            if platform.system() == 'Darwin':
                subprocess.run(['open', str(file_path)])
            elif platform.system() == 'Linux':
                subprocess.run(['xdg-open', str(file_path)])
            elif platform.system() == 'Windows':
                os.startfile(str(file_path))
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open file: {e}")
    
    def get_selected_items(self):
        selections = self.tree.selection()
        items = []
        for selection in selections:
            item = self.tree.item(selection)
            name = item['text']
            if name != '..':
                items.append(self.current_path / name)
        return items
    
    def get_current_path(self):
        return self.current_path
    
    def show_filter(self):
        """Show quick filter entry (Ctrl+S)"""
        if not self.filter_active:
            self.filter_entry.pack(fill=tk.X, padx=5, pady=2, after=self.path_entry)
            self.filter_entry.focus()
            self.filter_active = True
    
    def hide_filter(self, event=None):
        """Hide quick filter entry"""
        if self.filter_active:
            self.filter_entry.pack_forget()
            self.filter_var.set("")
            self.filter_text = ""
            self.filter_active = False
            self.refresh_list()
    
    def apply_filter(self, event=None):
        """Apply current filter"""
        self.filter_text = self.filter_var.get()
        self.refresh_list()
    
    def on_filter_change(self, *args):
        """Handle filter text changes"""
        self.filter_text = self.filter_var.get()
        if len(self.filter_text) > 2:  # Start filtering after 2 characters
            self.refresh_list()
        elif not self.filter_text:
            self.refresh_list()
    
    def update_font_size(self, font_size):
        """Update font size for all UI elements"""
        self.font_size = font_size
        self.tree_font = ('Arial', font_size)
        
        # Update tree font using ttk.Style
        style_name = f"Custom.{self.side}.Treeview"
        self.style.configure(style_name, font=self.tree_font)
        
        # Update path entry font
        self.path_entry.configure(font=('Monaco', font_size))
        self.filter_entry.configure(font=('Monaco', font_size))

class TotalCommander:
    def __init__(self, root):
        self.root = root
        self.root.title("Total Commander Clone - Fixed")
        self.root.geometry("1000x600")
        
        # Load settings
        self.settings_file = Path.home() / ".total_commander_settings.json"
        self.settings = self.load_settings()
        self.current_font_size = self.settings.get('font_size', 10)
        
        # Create menu
        self.create_menu()
        
        # Create main paned window
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        paned_window = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        paned_window.pack(fill=tk.BOTH, expand=True)
        
        # Create file panes
        self.left_pane = FilePane(paned_window, 'left', self.current_font_size)
        self.right_pane = FilePane(paned_window, 'right', self.current_font_size)
        
        paned_window.add(self.left_pane.frame, weight=1)
        paned_window.add(self.right_pane.frame, weight=1)
        
        # Create toolbar
        self.create_toolbar()
        
        # Set up keyboard bindings
        self.root.bind('<F3>', lambda e: self.view_file())
        self.root.bind('<F4>', lambda e: self.edit_file())
        self.root.bind('<F5>', lambda e: self.copy_files())
        self.root.bind('<F6>', lambda e: self.move_files())
        self.root.bind('<F7>', lambda e: self.create_directory())
        self.root.bind('<F8>', lambda e: self.delete_files())
        self.root.bind('<Tab>', self.switch_panes)
        self.root.bind('<Control-s>', lambda e: self.show_quick_filter())
        
        # Font size shortcuts
        self.root.bind('<Control-plus>', lambda e: self.increase_font_size())
        self.root.bind('<Control-equal>', lambda e: self.increase_font_size())
        self.root.bind('<Control-minus>', lambda e: self.decrease_font_size())
        self.root.bind('<Control-0>', lambda e: self.reset_font_size())
        
        self.active_pane = self.left_pane
        
        print("Total Commander initialized successfully")  # Debug
    
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="View (F3)", command=self.view_file)
        file_menu.add_command(label="Edit (F4)", command=self.edit_file)
        file_menu.add_separator()
        file_menu.add_command(label="Copy (F5)", command=self.copy_files)
        file_menu.add_command(label="Move (F6)", command=self.move_files)
        file_menu.add_command(label="New Folder (F7)", command=self.create_directory)
        file_menu.add_command(label="Delete (F8)", command=self.delete_files)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Refresh", command=self.refresh_panes)
    
    def create_toolbar(self):
        toolbar = ttk.Frame(self.root)
        toolbar.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=2)
        
        buttons = [
            ("F3 View", self.view_file),
            ("F4 Edit", self.edit_file),
            ("F5 Copy", self.copy_files),
            ("F6 Move", self.move_files),
            ("F7 MkDir", self.create_directory),
            ("F8 Delete", self.delete_files),
        ]
        
        for text, command in buttons:
            btn = ttk.Button(toolbar, text=text, command=command)
            btn.pack(side=tk.LEFT, padx=2)
    
    def switch_panes(self, event=None):
        self.active_pane = self.right_pane if self.active_pane == self.left_pane else self.left_pane
        return "break"
    
    def show_quick_filter(self):
        """Show quick filter in active pane (Ctrl+S)"""
        self.active_pane.show_filter()
    
    def refresh_panes(self):
        self.left_pane.refresh_list()
        self.right_pane.refresh_list()
    
    def view_file(self):
        selected = self.active_pane.get_selected_items()
        if selected and selected[0].is_file():
            self.show_file_content(selected[0])
    
    def show_file_content(self, file_path):
        try:
            window = tk.Toplevel(self.root)
            window.title(f"View - {file_path.name}")
            window.geometry("800x600")
            
            text_widget = tk.Text(window, wrap=tk.WORD, font=('Monaco', self.current_font_size))
            scrollbar = ttk.Scrollbar(window, orient=tk.VERTICAL, command=text_widget.yview)
            text_widget.configure(yscrollcommand=scrollbar.set)
            
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
                text_widget.insert(tk.END, content)
            
            text_widget.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Cannot view file: {e}")
    
    def edit_file(self):
        selected = self.active_pane.get_selected_items()
        if selected and selected[0].is_file():
            self.active_pane.open_file(selected[0])
    
    def copy_files(self):
        selected = self.active_pane.get_selected_items()
        if not selected:
            return
        
        inactive_pane = self.right_pane if self.active_pane == self.left_pane else self.left_pane
        target_dir = inactive_pane.get_current_path()
        
        for item in selected:
            try:
                target_path = target_dir / item.name
                if item.is_file():
                    shutil.copy2(item, target_path)
                else:
                    shutil.copytree(item, target_path, dirs_exist_ok=True)
            except Exception as e:
                messagebox.showerror("Error", f"Cannot copy {item.name}: {e}")
        
        self.refresh_panes()
    
    def move_files(self):
        selected = self.active_pane.get_selected_items()
        if not selected:
            return
        
        inactive_pane = self.right_pane if self.active_pane == self.left_pane else self.left_pane
        target_dir = inactive_pane.get_current_path()
        
        for item in selected:
            try:
                target_path = target_dir / item.name
                shutil.move(str(item), str(target_path))
            except Exception as e:
                messagebox.showerror("Error", f"Cannot move {item.name}: {e}")
        
        self.refresh_panes()
    
    def create_directory(self):
        name = simpledialog.askstring("New Directory", "Enter directory name:")
        if name:
            try:
                new_dir = self.active_pane.get_current_path() / name
                new_dir.mkdir()
                self.active_pane.refresh_list()
            except Exception as e:
                messagebox.showerror("Error", f"Cannot create directory: {e}")
    
    def delete_files(self):
        selected = self.active_pane.get_selected_items()
        if not selected:
            return
        
        file_list = "\n".join([item.name for item in selected])
        if messagebox.askyesno("Delete", f"Delete the following items?\n\n{file_list}"):
            for item in selected:
                try:
                    if item.is_file():
                        item.unlink()
                    else:
                        shutil.rmtree(item)
                except Exception as e:
                    messagebox.showerror("Error", f"Cannot delete {item.name}: {e}")
            
            self.active_pane.refresh_list()
    
    def load_settings(self):
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r') as f:
                    return json.load(f)
            return {}
        except Exception:
            return {}
    
    def save_settings(self):
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot save settings: {e}")
    
    def change_font_size(self, size):
        """Change font size to specific value"""
        self.current_font_size = size
        self.settings['font_size'] = size
        self.save_settings()
        
        # Update both panes
        self.left_pane.update_font_size(size)
        self.right_pane.update_font_size(size)
    
    def increase_font_size(self):
        """Increase font size by 1"""
        new_size = min(self.current_font_size + 1, 32)
        self.change_font_size(new_size)
    
    def decrease_font_size(self):
        """Decrease font size by 1"""
        new_size = max(self.current_font_size - 1, 6)
        self.change_font_size(new_size)
    
    def reset_font_size(self):
        """Reset font size to default (10)"""
        self.change_font_size(10)

def main():
    root = tk.Tk()
    app = TotalCommander(root)
    root.mainloop()

if __name__ == "__main__":
    main()