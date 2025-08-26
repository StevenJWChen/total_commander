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
    def __init__(self, parent, side, font_size=10, main_app=None):
        self.parent = parent
        self.side = side
        self.main_app = main_app  # Reference to TotalCommander instance
        self.current_path = Path.home()
        self.sort_column = 'name'
        self.sort_reverse = False
        self.view_mode = 'detailed'
        self.font_size = font_size
        self.tabs = [{'path': self.current_path, 'name': self.current_path.name or str(self.current_path)}]
        self.current_tab = 0
        self.filter_text = ""
        
        self.frame = ttk.Frame(parent, relief='flat', borderwidth=2)
        
        # Tab notebook for multiple directories
        self.notebook = ttk.Notebook(self.frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)
        
        # Create main tab frame
        self.main_tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.main_tab_frame, text=self.tabs[0]['name'])
        
        # Path entry
        self.path_var = tk.StringVar()
        self.path_var.set(str(self.current_path))
        
        self.path_entry = ttk.Entry(self.main_tab_frame, textvariable=self.path_var, font=('Monaco', self.font_size))
        self.path_entry.pack(fill=tk.X, padx=5, pady=2)
        self.path_entry.bind('<Return>', self.navigate_to_path)
        
        # Quick filter entry (initially hidden)
        self.filter_var = tk.StringVar()
        self.filter_entry = ttk.Entry(self.main_tab_frame, textvariable=self.filter_var, font=('Monaco', self.font_size))
        self.filter_entry.bind('<Return>', self.apply_filter)
        self.filter_entry.bind('<Escape>', self.hide_filter)
        self.filter_var.trace('w', self.on_filter_change)
        self.filter_active = False
        
        toolbar_frame = ttk.Frame(self.main_tab_frame)
        toolbar_frame.pack(fill=tk.X, padx=5, pady=1)
        
        self.view_btn = ttk.Button(toolbar_frame, text="Brief", command=self.toggle_view_mode, width=8)
        self.view_btn.pack(side=tk.LEFT, padx=2)
        
        ttk.Button(toolbar_frame, text="New Tab", command=self.new_tab, width=8).pack(side=tk.LEFT, padx=2)
        
        # Refresh button
        ttk.Button(toolbar_frame, text="⟳", command=self.refresh_list, width=3).pack(side=tk.LEFT, padx=2)
        
        sort_label = ttk.Label(toolbar_frame, text="Sort:")
        sort_label.pack(side=tk.LEFT, padx=(10, 2))
        
        self.sort_var = tk.StringVar(value="Name")
        sort_combo = ttk.Combobox(toolbar_frame, textvariable=self.sort_var, values=["Name", "Size", "Date"], width=8, state="readonly")
        sort_combo.pack(side=tk.LEFT, padx=2)
        sort_combo.bind('<<ComboboxSelected>>', self.change_sort)
        
        # Tree container for scrollbar  
        tree_frame = ttk.Frame(self.main_tab_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)
        
        # Create tree view within the tree frame
        self.tree = ttk.Treeview(tree_frame, show='tree headings')
        self.setup_tree_columns()
        
        self.tree.column('#0', width=200)
        
        # Configure tree font using ttk.Style
        self.style = ttk.Style()
        self.tree_font = ('Arial', self.font_size)
        style_name = f"Custom.{self.side}.Treeview"
        self.style.configure(style_name, font=self.tree_font)
        self.tree.configure(style=style_name)
        
        self.setup_tree_for_detailed_view()
        
        # Create scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack tree and scrollbar properly
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree.bind('<Double-Button-1>', self.on_double_click)
        self.tree.bind('<Return>', self.on_double_click)
        self.tree.bind('<BackSpace>', self.go_up)
        self.tree.bind('<Button-1>', self.on_single_click)  # Make pane active on click
        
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
        self.tree.delete(*self.tree.get_children())
        self.path_var.set(str(self.current_path))
        
        if self.current_path.parent != self.current_path:
            self.tree.insert('', 'end', text='..', values=('', ''), tags=('parent',))
        
        try:
            items = []
            for item in self.current_path.iterdir():
                try:
                    stat = item.stat()
                    if item.is_file():
                        size = self.format_size(stat.st_size)
                        raw_size = stat.st_size
                    else:
                        # Calculate directory size
                        dir_size = self.calculate_directory_size(item)
                        if dir_size >= 0:
                            size = self.format_size(dir_size)
                            raw_size = dir_size
                        elif dir_size == -1:
                            size = '>1000 files'  # Indicate large/inaccessible directory
                            raw_size = -1
                        else:
                            size = '<N/A>'
                            raw_size = -1
                    
                    modified = datetime.datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
                    raw_date = stat.st_mtime
                    items.append((item.name, size, modified, item.is_dir(), raw_size, raw_date))
                except (OSError, PermissionError):
                    items.append((item.name, '<N/A>', '<N/A>', item.is_dir(), 0, 0))
            
            items = self.sort_items(items)
            
            # Apply filter if active
            if self.filter_text:
                filtered_items = []
                for item in items:
                    name, size, modified, is_dir, raw_size, raw_date = item
                    if self.filter_text.lower() in name.lower():
                        filtered_items.append(item)
                items = filtered_items
            
            if self.view_mode == 'brief':
                self.populate_brief_view(items)
            else:
                self.populate_detailed_view(items)
                
        except PermissionError:
            messagebox.showerror("Error", "Permission denied accessing directory")
    
    def format_size(self, size):
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024:
                return f"{size:.1f} {unit}" if unit != 'B' else f"{size} {unit}"
            size /= 1024
        return f"{size:.1f} PB"
    
    def calculate_directory_size(self, directory_path, max_depth=3):
        """Calculate total size of all files in a directory (limited depth for performance)"""
        total_size = 0
        file_count = 0
        try:
            def get_dir_size(path, current_depth=0):
                nonlocal total_size, file_count
                if current_depth > max_depth:
                    return
                
                try:
                    for item in path.iterdir():
                        if file_count > 1000:  # Limit to prevent very slow operations
                            break
                        try:
                            if item.is_file():
                                total_size += item.stat().st_size
                                file_count += 1
                            elif item.is_dir() and current_depth < max_depth:
                                get_dir_size(item, current_depth + 1)
                        except (OSError, PermissionError):
                            continue
                except (OSError, PermissionError):
                    pass
            
            get_dir_size(directory_path)
            
        except (OSError, PermissionError):
            return -1
            
        # If we hit the limit, return -1 to indicate incomplete calculation
        if file_count > 1000:
            return -1
            
        return total_size
    
    def on_single_click(self, event=None):
        """Handle single click to make this pane active"""
        if self.main_app:
            self.main_app.set_active_pane(self)
    
    def on_double_click(self, event=None):
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        name = item['text']
        
        if name == '..':
            self.go_up()
        else:
            # Strip brackets from directory names for actual file operations
            actual_name = name[1:-1] if name.startswith('[') and name.endswith(']') else name
            target_path = self.current_path / actual_name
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
        """Open file with default system program (for double-click)"""
        try:
            if platform.system() == 'Darwin':
                subprocess.run(['open', str(file_path)])
            elif platform.system() == 'Linux':
                subprocess.run(['xdg-open', str(file_path)])
            elif platform.system() == 'Windows':
                os.startfile(str(file_path))
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open file: {e}")
    
    def edit_file_in_text_editor(self, file_path):
        """Open file in text editor (for F4 Edit)"""
        try:
            if platform.system() == 'Darwin':
                # Try TextEdit first, fallback to default text editor
                try:
                    subprocess.run(['open', '-a', 'TextEdit', str(file_path)])
                except:
                    subprocess.run(['open', '-t', str(file_path)])  # -t forces text editor
            elif platform.system() == 'Linux':
                # Try common text editors
                editors = ['gedit', 'kate', 'nano', 'vim']
                for editor in editors:
                    try:
                        subprocess.run([editor, str(file_path)])
                        break
                    except FileNotFoundError:
                        continue
                else:
                    # Fallback to default
                    subprocess.run(['xdg-open', str(file_path)])
            elif platform.system() == 'Windows':
                subprocess.run(['notepad', str(file_path)])
        except Exception as e:
            messagebox.showerror("Error", f"Cannot edit file: {e}")
    
    def get_selected_items(self):
        selections = self.tree.selection()
        items = []
        for selection in selections:
            item = self.tree.item(selection)
            name = item['text']
            if name != '..':
                # Strip brackets from directory names for actual file operations
                actual_name = name[1:-1] if name.startswith('[') and name.endswith(']') else name
                items.append(self.current_path / actual_name)
        return items
    
    def get_current_path(self):
        return self.current_path
    
    def setup_tree_columns(self):
        pass
    
    def setup_tree_for_detailed_view(self):
        self.tree.configure(columns=('size', 'modified'))
        self.tree.heading('#0', text='Name', command=lambda: self.sort_by('name'))
        self.tree.heading('size', text='Size', command=lambda: self.sort_by('size'))
        self.tree.heading('modified', text='Modified', command=lambda: self.sort_by('modified'))
        self.tree.column('size', width=80)
        self.tree.column('modified', width=120)
    
    def setup_tree_for_brief_view(self):
        self.tree.configure(columns=('col1', 'col2', 'col3'))
        self.tree.heading('#0', text='Name')
        self.tree.heading('col1', text='')
        self.tree.heading('col2', text='')  
        self.tree.heading('col3', text='')
        
        # Make columns narrower for brief view
        total_width = 400  # approximate pane width
        col_width = total_width // 4
        self.tree.column('#0', width=col_width)
        self.tree.column('col1', width=col_width)
        self.tree.column('col2', width=col_width)
        self.tree.column('col3', width=col_width)
    
    def populate_detailed_view(self, items):
        for name, size, modified, is_dir, raw_size, raw_date in items:
            tags = ('directory',) if is_dir else ('file',)
            # Display directories with brackets like Total Commander
            display_name = f'[{name}]' if is_dir else name
            self.tree.insert('', 'end', text=display_name, values=(size, modified), tags=tags)
    
    def populate_brief_view(self, items):
        # Group items into columns (4 columns total including main)
        columns_per_row = 4
        row_items = []
        
        for i in range(0, len(items), columns_per_row):
            row_group = items[i:i + columns_per_row]
            
            # First item goes in the main column (#0)
            if row_group:
                main_item = row_group[0]
                name, size, modified, is_dir, raw_size, raw_date = main_item
                
                # Format name with brackets for directories, then truncate
                formatted_name = f'[{name}]' if is_dir else name
                display_name = formatted_name[:18] + "..." if len(formatted_name) > 18 else formatted_name
                tags = ('directory',) if is_dir else ('file',)
                
                # Fill additional columns with other items in this row
                col_values = []
                for j in range(1, columns_per_row):
                    if j < len(row_group):
                        col_name = row_group[j][0]
                        col_is_dir = row_group[j][3]  # is_dir flag
                        col_formatted = f'[{col_name}]' if col_is_dir else col_name
                        col_display = col_formatted[:18] + "..." if len(col_formatted) > 18 else col_formatted
                        col_values.append(col_display)
                    else:
                        col_values.append("")
                
                # Pad to 3 columns
                while len(col_values) < 3:
                    col_values.append("")
                
                self.tree.insert('', 'end', text=display_name, values=tuple(col_values), tags=tags)
    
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
    
    def sort_items(self, items):
        if self.sort_column == 'name':
            return sorted(items, key=lambda x: (not x[3], x[0].lower()), reverse=self.sort_reverse)
        elif self.sort_column == 'size':
            return sorted(items, key=lambda x: (not x[3], x[4]), reverse=self.sort_reverse)
        elif self.sort_column == 'modified':
            return sorted(items, key=lambda x: (not x[3], x[5]), reverse=self.sort_reverse)
        else:
            return sorted(items, key=lambda x: (not x[3], x[0].lower()), reverse=self.sort_reverse)
    
    def toggle_view_mode(self):
        self.view_mode = 'brief' if self.view_mode == 'detailed' else 'detailed'
        
        if self.view_mode == 'brief':
            self.setup_tree_for_brief_view()
        else:
            self.setup_tree_for_detailed_view()
        
        # Update button text using stored reference
        if hasattr(self, 'view_btn'):
            self.view_btn.configure(text="Detailed" if self.view_mode == 'brief' else "Brief")
        
        self.refresh_list()
    
    def new_tab(self):
        """Create a new tab with current directory"""
        new_path = self.current_path
        tab_name = new_path.name or str(new_path)
        
        self.tabs.append({'path': new_path, 'name': tab_name})
        
        # Create new tab frame
        new_frame = ttk.Frame(self.notebook)
        self.notebook.add(new_frame, text=tab_name)
        self.notebook.select(len(self.tabs) - 1)
        self.current_tab = len(self.tabs) - 1
    
    def show_filter(self):
        """Show quick filter entry (Ctrl+S)"""
        if not self.filter_active:
            self.filter_entry.pack(fill=tk.X, padx=5, pady=2, before=self.main_tab_frame.winfo_children()[1])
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
        
        # Update path entry font (this one can use font directly)
        self.path_entry.configure(font=('Monaco', font_size))
    
    def set_focus_state(self, is_active):
        """Set visual focus state for this pane"""
        if is_active:
            # Active pane - show with a subtle border or background
            self.frame.configure(relief='solid', borderwidth=1)
        else:
            # Inactive pane - flat appearance
            self.frame.configure(relief='flat', borderwidth=1)

class TotalCommander:
    def __init__(self, root):
        self.root = root
        self.root.title("Total Commander Clone")
        self.root.geometry("1000x600")
        
        self.hotlist_file = Path.home() / ".total_commander_hotlist.json"
        self.directory_hotkeys_file = Path.home() / ".total_commander_hotkeys.json"
        self.settings_file = Path.home() / ".total_commander_settings.json"
        self.hotlist = self.load_hotlist()
        self.directory_hotkeys = self.load_directory_hotkeys()
        self.settings = self.load_settings()
        self.current_font_size = self.settings.get('font_size', 10)
        
        self.create_menu()
        
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        paned_window = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        paned_window.pack(fill=tk.BOTH, expand=True)
        
        self.left_pane = FilePane(paned_window, 'left', self.current_font_size, self)
        self.right_pane = FilePane(paned_window, 'right', self.current_font_size, self)
        
        paned_window.add(self.left_pane.frame, weight=1)
        paned_window.add(self.right_pane.frame, weight=1)
        
        self.create_toolbar()
        
        self.root.bind('<F3>', lambda e: self.view_file())
        self.root.bind('<F4>', lambda e: self.edit_file())
        self.root.bind('<F5>', lambda e: self.copy_files())
        self.root.bind('<F6>', lambda e: self.move_files())
        self.root.bind('<F7>', lambda e: self.create_directory())
        self.root.bind('<F8>', lambda e: self.delete_files())
        self.root.bind('<Tab>', self.switch_panes)
        self.root.bind('<Control-d>', lambda e: self.change_directory())
        self.root.bind('<Control-h>', lambda e: self.directory_hotlist())
        self.root.bind('<Control-s>', lambda e: self.show_quick_filter())
        self.root.bind('<Control-r>', lambda e: self.refresh_active_pane())
        
        # Font size shortcuts
        self.root.bind('<Control-plus>', lambda e: self.increase_font_size())
        self.root.bind('<Control-equal>', lambda e: self.increase_font_size())  # = key without shift
        self.root.bind('<Control-minus>', lambda e: self.decrease_font_size())
        self.root.bind('<Control-0>', lambda e: self.reset_font_size())
        
        # Directory hotkeys (Ctrl+1 to Ctrl+9, skip Ctrl+0 as it's for font reset)
        for i in range(1, 10):
            self.root.bind(f'<Control-Key-{i}>', lambda e, num=i: self.goto_directory_hotkey(num))
        
        self.active_pane = self.left_pane
        
        # Initialize visual focus
        self.update_pane_focus()
        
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
        view_menu.add_command(label="Refresh Both Panes", command=self.refresh_panes)
        view_menu.add_command(label="Refresh Active Pane (Ctrl+R)", command=self.refresh_active_pane)
        view_menu.add_separator()
        
        font_menu = tk.Menu(view_menu, tearoff=0)
        view_menu.add_cascade(label="Font Size", menu=font_menu)
        font_sizes = [8, 9, 10, 11, 12, 14, 16, 18, 20, 24]
        for size in font_sizes:
            font_menu.add_command(label=f"{size}pt", command=lambda s=size: self.change_font_size(s))
        
        view_menu.add_separator()
        view_menu.add_command(label="Increase Font Size (Ctrl++)", command=self.increase_font_size)
        view_menu.add_command(label="Decrease Font Size (Ctrl+-)", command=self.decrease_font_size)
        view_menu.add_command(label="Reset Font Size (Ctrl+0)", command=self.reset_font_size)
        
        search_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Search", menu=search_menu)
        search_menu.add_command(label="Find Files", command=self.search_files)
        
        commands_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Commands", menu=commands_menu)
        commands_menu.add_command(label="Change Directory (Ctrl+D)", command=self.change_directory)
        commands_menu.add_command(label="Directory Hotlist (Ctrl+H)", command=self.directory_hotlist)
        commands_menu.add_separator()
        commands_menu.add_command(label="Configure Directory Hotkeys", command=self.configure_directory_hotkeys)
        
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Multi-Rename Tool", command=self.multi_rename_tool)
        tools_menu.add_command(label="Compare Directories", command=self.compare_directories)
        tools_menu.add_command(label="Synchronize Directories", command=self.synchronize_directories)
        tools_menu.add_separator()
        tools_menu.add_command(label="Archive Manager", command=self.archive_manager)
        
        network_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Network", menu=network_menu)
        network_menu.add_command(label="Connect to SMB", command=self.connect_smb)
        network_menu.add_command(label="FTP Client", command=self.ftp_client)
        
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
    
    def set_active_pane(self, pane):
        """Set the active pane (called when user clicks on a pane)"""
        self.active_pane = pane
        # Update visual indication if needed
        self.update_pane_focus()
    
    def update_pane_focus(self):
        """Update visual focus indication for panes"""
        self.left_pane.set_focus_state(self.active_pane == self.left_pane)
        self.right_pane.set_focus_state(self.active_pane == self.right_pane)
    
    def switch_panes(self, event=None):
        """Switch between panes using Tab key"""
        self.active_pane = self.right_pane if self.active_pane == self.left_pane else self.left_pane
        self.update_pane_focus()
        return "break"
    
    def get_inactive_pane(self):
        """Get the inactive pane (destination for copy/move operations)"""
        return self.right_pane if self.active_pane == self.left_pane else self.left_pane
    
    def view_file(self):
        selected = self.active_pane.get_selected_items()
        if selected and selected[0].is_file():
            self.show_file_content(selected[0])
        elif selected:
            messagebox.showinfo("Info", f"'{selected[0].name}' is a directory, not a file.")
        else:
            messagebox.showinfo("Info", "Please select a file to view (F3)")
    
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
            self.active_pane.edit_file_in_text_editor(selected[0])
        elif selected:
            messagebox.showinfo("Info", f"'{selected[0].name}' is a directory, not a file.")
        else:
            messagebox.showinfo("Info", "Please select a file to edit (F4)")
    
    def copy_files(self):
        selected = self.active_pane.get_selected_items()
        if not selected:
            return
        
        target_dir = self.get_inactive_pane().get_current_path()
        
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
        
        target_dir = self.get_inactive_pane().get_current_path()
        
        for item in selected:
            try:
                target_path = target_dir / item.name
                shutil.move(str(item), str(target_path))
            except Exception as e:
                messagebox.showerror("Error", f"Cannot move {item.name}: {e}")
        
        self.refresh_panes()
    
    def create_directory(self):
        name = tk.simpledialog.askstring("New Directory", "Enter directory name:")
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
    
    def refresh_panes(self):
        self.left_pane.refresh_list()
        self.right_pane.refresh_list()
    
    def refresh_active_pane(self):
        """Refresh only the active pane (Ctrl+R)"""
        self.active_pane.refresh_list()
    
    def search_files(self):
        search_window = tk.Toplevel(self.root)
        search_window.title("Search Files")
        search_window.geometry("600x400")
        search_window.transient(self.root)
        search_window.grab_set()
        
        search_frame = ttk.Frame(search_window)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(search_frame, text="Search for:").pack(side=tk.LEFT)
        search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=search_var, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(search_frame, text="In:").pack(side=tk.LEFT, padx=(10, 0))
        path_var = tk.StringVar()
        path_var.set(str(self.active_pane.get_current_path()))
        path_entry = ttk.Entry(search_frame, textvariable=path_var, width=40)
        path_entry.pack(side=tk.LEFT, padx=5)
        
        search_btn = ttk.Button(search_frame, text="Search", 
                               command=lambda: self.perform_search(search_var.get(), path_var.get(), results_tree, search_window))
        search_btn.pack(side=tk.LEFT, padx=5)
        
        results_frame = ttk.Frame(search_window)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        results_tree = ttk.Treeview(results_frame, columns=('path', 'size', 'modified'), show='tree headings')
        results_tree.heading('#0', text='Name')
        results_tree.heading('path', text='Path')
        results_tree.heading('size', text='Size')
        results_tree.heading('modified', text='Modified')
        
        results_tree.column('#0', width=150)
        results_tree.column('path', width=250)
        results_tree.column('size', width=80)
        results_tree.column('modified', width=120)
        
        results_scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=results_tree.yview)
        results_tree.configure(yscrollcommand=results_scrollbar.set)
        
        results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        results_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        results_tree.bind('<Double-Button-1>', lambda e: self.open_search_result(results_tree, search_window))
        
        search_entry.focus()
        search_entry.bind('<Return>', lambda e: search_btn.invoke())
    
    def perform_search(self, pattern, search_path, results_tree, search_window):
        def search_thread():
            results_tree.delete(*results_tree.get_children())
            
            try:
                search_dir = Path(search_path).expanduser().resolve()
                if not search_dir.exists():
                    messagebox.showerror("Error", "Search path does not exist")
                    return
                
                for root, dirs, files in os.walk(search_dir):
                    for filename in files + dirs:
                        if fnmatch.fnmatch(filename.lower(), pattern.lower()):
                            file_path = Path(root) / filename
                            try:
                                stat = file_path.stat()
                                if file_path.is_file():
                                    size = self.left_pane.format_size(stat.st_size)
                                else:
                                    # For search, show empty size for directories to avoid slowdown
                                    size = ''
                                modified = datetime.datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
                                
                                results_tree.insert('', 'end', text=filename, 
                                                   values=(str(file_path.parent), size, modified),
                                                   tags=('file_result',))
                            except (OSError, PermissionError):
                                continue
                                
            except Exception as e:
                messagebox.showerror("Error", f"Search failed: {e}")
        
        threading.Thread(target=search_thread, daemon=True).start()
    
    def open_search_result(self, results_tree, search_window):
        selection = results_tree.selection()
        if not selection:
            return
        
        item = results_tree.item(selection[0])
        filename = item['text']
        path = item['values'][0]
        
        full_path = Path(path) / filename
        
        if full_path.is_dir():
            self.active_pane.current_path = full_path
            self.active_pane.refresh_list()
        else:
            self.active_pane.current_path = full_path.parent
            self.active_pane.refresh_list()
            self.active_pane.open_file(full_path)
        
        search_window.destroy()
    
    def load_hotlist(self):
        try:
            if self.hotlist_file.exists():
                with open(self.hotlist_file, 'r') as f:
                    return json.load(f)
            return []
        except Exception:
            return []
    
    def save_hotlist(self):
        try:
            with open(self.hotlist_file, 'w') as f:
                json.dump(self.hotlist, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot save directory hotlist: {e}")
    
    def load_directory_hotkeys(self):
        try:
            if self.directory_hotkeys_file.exists():
                with open(self.directory_hotkeys_file, 'r') as f:
                    return json.load(f)
            return {}
        except Exception:
            return {}
    
    def save_directory_hotkeys(self):
        try:
            with open(self.directory_hotkeys_file, 'w') as f:
                json.dump(self.directory_hotkeys, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot save directory hotkeys: {e}")
    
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
    
    def show_quick_filter(self):
        """Show quick filter in active pane (Ctrl+S)"""
        self.active_pane.show_filter()
    
    def multi_rename_tool(self):
        """Multi-rename tool for batch file renaming"""
        selected = self.active_pane.get_selected_items()
        if not selected:
            messagebox.showinfo("Info", "Please select files to rename")
            return
        
        rename_window = tk.Toplevel(self.root)
        rename_window.title("Multi-Rename Tool")
        rename_window.geometry("600x500")
        rename_window.transient(self.root)
        rename_window.grab_set()
        
        frame = ttk.Frame(rename_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # File list
        ttk.Label(frame, text=f"Selected Files ({len(selected)}):").pack(anchor=tk.W)
        files_frame = ttk.Frame(frame)
        files_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        files_tree = ttk.Treeview(files_frame, columns=('new_name',), show='tree headings')
        files_tree.heading('#0', text='Current Name')
        files_tree.heading('new_name', text='New Name')
        
        files_scrollbar = ttk.Scrollbar(files_frame, orient=tk.VERTICAL, command=files_tree.yview)
        files_tree.configure(yscrollcommand=files_scrollbar.set)
        
        files_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        files_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate file list
        for file_path in selected:
            files_tree.insert('', 'end', text=file_path.name, values=(file_path.name,))
        
        # Rename options
        options_frame = ttk.Frame(frame)
        options_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(options_frame, text="Rename Pattern:").pack(anchor=tk.W)
        pattern_var = tk.StringVar(value="[N]")
        pattern_entry = ttk.Entry(options_frame, textvariable=pattern_var)
        pattern_entry.pack(fill=tk.X, pady=(2, 5))
        
        ttk.Label(options_frame, text="[N] = Name, [C] = Counter, [E] = Extension").pack(anchor=tk.W, font=('Arial', 9, 'italic'))
        
        counter_frame = ttk.Frame(options_frame)
        counter_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(counter_frame, text="Counter start:").pack(side=tk.LEFT)
        counter_var = tk.StringVar(value="1")
        counter_entry = ttk.Entry(counter_frame, textvariable=counter_var, width=10)
        counter_entry.pack(side=tk.LEFT, padx=(5, 10))
        
        ttk.Label(counter_frame, text="Step:").pack(side=tk.LEFT)
        step_var = tk.StringVar(value="1")
        step_entry = ttk.Entry(counter_frame, textvariable=step_var, width=10)
        step_entry.pack(side=tk.LEFT, padx=5)
        
        def preview_rename():
            pattern = pattern_var.get()
            counter_start = int(counter_var.get() or 1)
            step = int(step_var.get() or 1)
            counter = counter_start
            
            for child in files_tree.get_children():
                item = files_tree.item(child)
                old_name = item['text']
                
                # Parse pattern
                new_name = pattern
                name_without_ext = Path(old_name).stem
                ext = Path(old_name).suffix
                
                new_name = new_name.replace('[N]', name_without_ext)
                new_name = new_name.replace('[C]', str(counter))
                new_name = new_name.replace('[E]', ext)
                
                files_tree.set(child, 'new_name', new_name)
                counter += step
        
        def apply_rename():
            if messagebox.askyesno("Confirm", "Apply rename operations?"):
                for child in files_tree.get_children():
                    item = files_tree.item(child)
                    old_name = item['text']
                    new_name = item['values'][0]
                    
                    if old_name != new_name:
                        old_path = self.active_pane.get_current_path() / old_name
                        new_path = self.active_pane.get_current_path() / new_name
                        try:
                            old_path.rename(new_path)
                        except Exception as e:
                            messagebox.showerror("Error", f"Cannot rename {old_name}: {e}")
                
                self.active_pane.refresh_list()
                rename_window.destroy()
        
        # Buttons
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Preview", command=preview_rename).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Apply", command=apply_rename).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=rename_window.destroy).pack(side=tk.RIGHT, padx=5)
        
        # Auto-preview on pattern change
        pattern_var.trace('w', lambda *args: preview_rename())
        counter_var.trace('w', lambda *args: preview_rename())
        step_var.trace('w', lambda *args: preview_rename())
        
        preview_rename()
    
    def compare_directories(self):
        """Compare directories between left and right panes"""
        messagebox.showinfo("Compare Directories", 
            "Directory comparison feature would analyze differences between left and right panes.\n\n"
            "This would show:\n"
            "• Files only in left pane\n"
            "• Files only in right pane\n"
            "• Files with different sizes/dates\n"
            "• Identical files\n\n"
            "Feature coming in future update!")
    
    def synchronize_directories(self):
        """Synchronize directories between panes"""
        messagebox.showinfo("Synchronize Directories", 
            "Directory synchronization would keep folders in sync.\n\n"
            "Options would include:\n"
            "• One-way sync (left to right or right to left)\n"
            "• Two-way sync\n"
            "• Size/date comparison\n"
            "• Preview changes before applying\n\n"
            "Feature coming in future update!")
    
    def archive_manager(self):
        """Archive manager for ZIP, RAR, 7z files"""
        selected = self.active_pane.get_selected_items()
        
        # Check if we have zip module available
        try:
            import zipfile
            
            if selected and len(selected) == 1 and selected[0].suffix.lower() in ['.zip', '.jar']:
                # View archive contents
                self.view_archive(selected[0])
            else:
                # Create new archive
                self.create_archive(selected)
                
        except ImportError:
            messagebox.showerror("Error", "Archive support requires zipfile module")
    
    def view_archive(self, archive_path):
        """View contents of a ZIP archive"""
        import zipfile
        
        try:
            archive_window = tk.Toplevel(self.root)
            archive_window.title(f"Archive - {archive_path.name}")
            archive_window.geometry("600x400")
            archive_window.transient(self.root)
            
            frame = ttk.Frame(archive_window)
            frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            archive_tree = ttk.Treeview(frame, columns=('size', 'date'), show='tree headings')
            archive_tree.heading('#0', text='Name')
            archive_tree.heading('size', text='Size')
            archive_tree.heading('date', text='Modified')
            
            archive_scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=archive_tree.yview)
            archive_tree.configure(yscrollcommand=archive_scrollbar.set)
            
            archive_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            archive_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Read archive contents
            with zipfile.ZipFile(archive_path, 'r') as zf:
                for info in zf.infolist():
                    size = self.left_pane.format_size(info.file_size)
                    date = datetime.datetime(*info.date_time).strftime('%Y-%m-%d %H:%M')
                    archive_tree.insert('', 'end', text=info.filename, values=(size, date))
            
            button_frame = ttk.Frame(archive_window)
            button_frame.pack(fill=tk.X, pady=(10, 0))
            
            def extract_selected():
                selection = archive_tree.selection()
                if selection:
                    target_dir = filedialog.askdirectory(title="Select extraction directory")
                    if target_dir:
                        with zipfile.ZipFile(archive_path, 'r') as zf:
                            for sel in selection:
                                item = archive_tree.item(sel)
                                filename = item['text']
                                zf.extract(filename, target_dir)
                        messagebox.showinfo("Success", "Files extracted successfully")
                        self.active_pane.refresh_list()
            
            ttk.Button(button_frame, text="Extract Selected", command=extract_selected).pack(side=tk.LEFT, padx=5)
            ttk.Button(button_frame, text="Close", command=archive_window.destroy).pack(side=tk.RIGHT, padx=5)
            
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open archive: {e}")
    
    def create_archive(self, selected_files):
        """Create new ZIP archive from selected files"""
        import zipfile
        
        if not selected_files:
            messagebox.showinfo("Info", "Please select files to archive")
            return
        
        archive_name = simpledialog.askstring("Create Archive", "Enter archive name (without extension):")
        if archive_name:
            archive_path = self.active_pane.get_current_path() / f"{archive_name}.zip"
            
            try:
                with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                    for file_path in selected_files:
                        if file_path.is_file():
                            zf.write(file_path, file_path.name)
                        elif file_path.is_dir():
                            for root, dirs, files in os.walk(file_path):
                                for file in files:
                                    file_full_path = Path(root) / file
                                    arc_name = str(file_full_path.relative_to(file_path.parent))
                                    zf.write(file_full_path, arc_name)
                
                messagebox.showinfo("Success", f"Archive created: {archive_path.name}")
                self.active_pane.refresh_list()
                
            except Exception as e:
                messagebox.showerror("Error", f"Cannot create archive: {e}")
    
    def ftp_client(self):
        """Basic FTP client functionality"""
        messagebox.showinfo("FTP Client", 
            "FTP Client would provide:\n\n"
            "• Connect to FTP/FTPS servers\n"
            "• Browse remote directories\n"
            "• Upload/download files\n"
            "• Queue management\n"
            "• Site manager for saved connections\n\n"
            "Feature coming in future update!")
    
    def change_directory(self):
        """Ctrl+D - Change directory dialog like Total Commander"""
        change_dir_window = tk.Toplevel(self.root)
        change_dir_window.title("Change Directory")
        change_dir_window.geometry("500x350")
        change_dir_window.transient(self.root)
        change_dir_window.grab_set()
        
        frame = ttk.Frame(change_dir_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Path entry
        path_frame = ttk.Frame(frame)
        path_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(path_frame, text="Directory:").pack(anchor=tk.W)
        path_var = tk.StringVar(value=str(self.active_pane.get_current_path()))
        path_entry = ttk.Entry(path_frame, textvariable=path_var, font=('Monaco', self.current_font_size))
        path_entry.pack(fill=tk.X, pady=(2, 0))
        
        # Directory tree for browsing
        tree_frame = ttk.Frame(frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        dir_tree = ttk.Treeview(tree_frame)
        dir_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=dir_tree.yview)
        dir_tree.configure(yscrollcommand=dir_scrollbar.set)
        
        dir_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        dir_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate tree with directories
        def populate_tree(parent_item, path):
            try:
                for item in Path(path).iterdir():
                    if item.is_dir() and not item.name.startswith('.'):
                        dir_tree.insert(parent_item, 'end', text=item.name, values=(str(item),))
            except (PermissionError, OSError):
                pass
        
        # Add root directories
        if platform.system() == 'Darwin':
            root_dirs = ['/Applications', '/Users', '/System', '/Volumes']
        elif platform.system() == 'Linux':
            root_dirs = ['/home', '/usr', '/var', '/etc', '/tmp']
        else:
            root_dirs = ['C:\\', 'D:\\', 'E:\\']
        
        for root_dir in root_dirs:
            if Path(root_dir).exists():
                root_item = dir_tree.insert('', 'end', text=root_dir, values=(root_dir,))
                populate_tree(root_item, root_dir)
        
        def on_tree_select(event):
            selection = dir_tree.selection()
            if selection:
                item = dir_tree.item(selection[0])
                path_var.set(item['values'][0])
        
        dir_tree.bind('<Button-1>', on_tree_select)
        
        # Buttons
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X)
        
        def go_to_dir():
            path = path_var.get()
            try:
                target_path = Path(path).expanduser().resolve()
                if target_path.exists() and target_path.is_dir():
                    self.active_pane.current_path = target_path
                    self.active_pane.refresh_list()
                    change_dir_window.destroy()
                else:
                    messagebox.showerror("Error", "Directory does not exist")
            except Exception as e:
                messagebox.showerror("Error", f"Cannot change directory: {e}")
        
        def add_to_hotlist():
            path = path_var.get()
            if path and path not in self.hotlist:
                self.hotlist.append(path)
                self.save_hotlist()
                messagebox.showinfo("Added", "Directory added to hotlist")
        
        ttk.Button(button_frame, text="OK", command=go_to_dir).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Add to Hotlist", command=add_to_hotlist).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=change_dir_window.destroy).pack(side=tk.RIGHT, padx=5)
        
        path_entry.focus()
        path_entry.select_range(0, tk.END)
    
    def directory_hotlist(self):
        """Ctrl+H - Directory hotlist like Total Commander"""
        hotlist_window = tk.Toplevel(self.root)
        hotlist_window.title("Directory Hotlist")
        hotlist_window.geometry("600x400")
        hotlist_window.transient(self.root)
        hotlist_window.grab_set()
        
        frame = ttk.Frame(hotlist_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        hotlist_tree = ttk.Treeview(frame, show='tree')
        hotlist_tree.heading('#0', text='Directory')
        
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=hotlist_tree.yview)
        hotlist_tree.configure(yscrollcommand=scrollbar.set)
        
        hotlist_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate hotlist
        def refresh_hotlist():
            hotlist_tree.delete(*hotlist_tree.get_children())
            for path in self.hotlist:
                hotlist_tree.insert('', 'end', text=path, values=(path,))
        
        refresh_hotlist()
        
        button_frame = ttk.Frame(hotlist_window)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        def go_to_selected():
            selection = hotlist_tree.selection()
            if selection:
                item = hotlist_tree.item(selection[0])
                path = item['text']
                try:
                    self.active_pane.current_path = Path(path)
                    self.active_pane.refresh_list()
                    hotlist_window.destroy()
                except Exception as e:
                    messagebox.showerror("Error", f"Cannot navigate to directory: {e}")
        
        def add_current():
            current_path = str(self.active_pane.get_current_path())
            if current_path not in self.hotlist:
                self.hotlist.append(current_path)
                self.save_hotlist()
                refresh_hotlist()
        
        def delete_selected():
            selection = hotlist_tree.selection()
            if selection:
                item = hotlist_tree.item(selection[0])
                path = item['text']
                if messagebox.askyesno("Delete", f"Remove from hotlist:\n{path}"):
                    self.hotlist.remove(path)
                    self.save_hotlist()
                    refresh_hotlist()
        
        ttk.Button(button_frame, text="Go To", command=go_to_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Add Current", command=add_current).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Delete", command=delete_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Close", command=hotlist_window.destroy).pack(side=tk.RIGHT, padx=5)
        
        hotlist_tree.bind('<Double-Button-1>', lambda e: go_to_selected())
    
    def configure_directory_hotkeys(self):
        """Configure Ctrl+0 to Ctrl+9 directory hotkeys"""
        config_window = tk.Toplevel(self.root)
        config_window.title("Configure Directory Hotkeys")
        config_window.geometry("500x350")
        config_window.transient(self.root)
        config_window.grab_set()
        
        frame = ttk.Frame(config_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(frame, text="Configure hotkeys Ctrl+1 to Ctrl+9 for quick directory access:").pack(anchor=tk.W, pady=(0, 10))
        ttk.Label(frame, text="(Ctrl+0 is reserved for font reset)", font=('Arial', 9, 'italic')).pack(anchor=tk.W, pady=(0, 10))
        
        hotkey_vars = {}
        
        for i in range(1, 10):  # Skip 0, start from 1
            hotkey_frame = ttk.Frame(frame)
            hotkey_frame.pack(fill=tk.X, pady=2)
            
            ttk.Label(hotkey_frame, text=f"Ctrl+{i}:", width=8).pack(side=tk.LEFT)
            
            var = tk.StringVar(value=self.directory_hotkeys.get(str(i), ""))
            hotkey_vars[str(i)] = var
            
            entry = ttk.Entry(hotkey_frame, textvariable=var)
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
            
            def browse_for_dir(hotkey_num=i):
                dir_path = filedialog.askdirectory(title=f"Select directory for Ctrl+{hotkey_num}")
                if dir_path:
                    hotkey_vars[str(hotkey_num)].set(dir_path)
            
            ttk.Button(hotkey_frame, text="Browse", command=lambda i=i: browse_for_dir(i)).pack(side=tk.RIGHT, padx=(5, 0))
        
        button_frame = ttk.Frame(config_window)
        button_frame.pack(fill=tk.X, padx=10, pady=(10, 0))
        
        def save_hotkeys():
            for i in range(1, 10):  # Skip 0, start from 1
                key = str(i)
                value = hotkey_vars[key].get().strip()
                if value:
                    self.directory_hotkeys[key] = value
                elif key in self.directory_hotkeys:
                    del self.directory_hotkeys[key]
            self.save_directory_hotkeys()
            config_window.destroy()
        
        ttk.Button(button_frame, text="Save", command=save_hotkeys).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=config_window.destroy).pack(side=tk.RIGHT, padx=5)
    
    def goto_directory_hotkey(self, num):
        """Handle Ctrl+1 to Ctrl+9 hotkeys (Ctrl+0 is reserved for font reset)"""
        if num == 0:
            return  # Ctrl+0 is handled by font reset
            
        key = str(num)
        if key in self.directory_hotkeys:
            path = self.directory_hotkeys[key]
            try:
                target_path = Path(path).expanduser().resolve()
                if target_path.exists() and target_path.is_dir():
                    self.active_pane.current_path = target_path
                    self.active_pane.refresh_list()
                else:
                    messagebox.showerror("Error", f"Directory does not exist: {path}")
            except Exception as e:
                messagebox.showerror("Error", f"Cannot navigate to directory: {e}")
        else:
            messagebox.showinfo("Info", f"No directory assigned to Ctrl+{num}\nUse Commands > Configure Directory Hotkeys to set it up.")
    
    def connect_smb(self):
        smb_window = tk.Toplevel(self.root)
        smb_window.title("Connect to SMB Server")
        smb_window.geometry("400x300")
        smb_window.transient(self.root)
        smb_window.grab_set()
        
        frame = ttk.Frame(smb_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(frame, text="Server:").pack(anchor=tk.W)
        server_var = tk.StringVar()
        server_entry = ttk.Entry(frame, textvariable=server_var, width=40)
        server_entry.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(frame, text="Share:").pack(anchor=tk.W)
        share_var = tk.StringVar()
        share_entry = ttk.Entry(frame, textvariable=share_var, width=40)
        share_entry.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(frame, text="Username:").pack(anchor=tk.W)
        user_var = tk.StringVar()
        user_entry = ttk.Entry(frame, textvariable=user_var, width=40)
        user_entry.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(frame, text="Password:").pack(anchor=tk.W)
        pass_var = tk.StringVar()
        pass_entry = ttk.Entry(frame, textvariable=pass_var, show="*", width=40)
        pass_entry.pack(fill=tk.X, pady=(0, 20))
        
        def connect():
            server = server_var.get()
            share = share_var.get()
            username = user_var.get()
            password = pass_var.get()
            
            if not server or not share:
                messagebox.showerror("Error", "Server and Share are required")
                return
            
            try:
                if platform.system() == 'Darwin':
                    # macOS SMB mount
                    mount_point = f"/Volumes/{share}"
                    smb_url = f"smb://{username}:{urllib.parse.quote(password)}@{server}/{share}"
                    
                    # Create mount directory if it doesn't exist
                    os.makedirs(mount_point, exist_ok=True)
                    
                    # Mount the SMB share
                    result = subprocess.run(['mount', '-t', 'smbfs', smb_url, mount_point], 
                                          capture_output=True, text=True)
                    
                    if result.returncode == 0:
                        self.active_pane.current_path = Path(mount_point)
                        self.active_pane.refresh_list()
                        smb_window.destroy()
                        messagebox.showinfo("Success", f"Connected to {server}/{share}")
                    else:
                        messagebox.showerror("Error", f"Cannot mount SMB share: {result.stderr}")
                        
                elif platform.system() == 'Linux':
                    # Linux SMB mount using cifs-utils
                    mount_point = f"/mnt/{share}"
                    
                    # This would require root privileges and cifs-utils
                    messagebox.showinfo("SMB Mount", 
                        f"On Linux, please manually mount:\n"
                        f"sudo mount -t cifs //{server}/{share} {mount_point} "
                        f"-o username={username}")
                        
                else:
                    # Windows UNC path
                    unc_path = f"\\\\{server}\\{share}"
                    try:
                        self.active_pane.current_path = Path(unc_path)
                        self.active_pane.refresh_list()
                        smb_window.destroy()
                        messagebox.showinfo("Success", f"Connected to {unc_path}")
                    except Exception as e:
                        messagebox.showerror("Error", f"Cannot access network path: {e}")
                        
            except Exception as e:
                messagebox.showerror("Error", f"SMB connection failed: {e}")
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Connect", command=connect).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=smb_window.destroy).pack(side=tk.RIGHT, padx=5)
        
        server_entry.focus()

def main():
    root = tk.Tk()
    app = TotalCommander(root)
    root.mainloop()

if __name__ == "__main__":
    main()