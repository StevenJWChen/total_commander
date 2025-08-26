#!/usr/bin/env python3
"""
Simple test script to verify font functionality works
"""

import tkinter as tk
from tkinter import ttk

def test_style_font():
    """Test that ttk.Style font configuration works"""
    root = tk.Tk()
    root.geometry("400x300")
    
    # Create style
    style = ttk.Style()
    
    # Create treeview with custom style
    tree_font = ('Arial', 14)
    style_name = "Test.Treeview"
    style.configure(style_name, font=tree_font)
    
    tree = ttk.Treeview(root, style=style_name)
    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # Add some test data
    tree.insert('', 'end', text='Test File 1')
    tree.insert('', 'end', text='Test File 2')
    tree.insert('', 'end', text='Test Directory')
    
    # Test font update
    def change_font():
        new_font = ('Arial', 18)
        style.configure(style_name, font=new_font)
    
    button = tk.Button(root, text="Change Font", command=change_font)
    button.pack(pady=5)
    
    print("Font test window created. Close window to continue.")
    root.mainloop()

if __name__ == "__main__":
    test_style_font()
    print("Font test completed successfully!")