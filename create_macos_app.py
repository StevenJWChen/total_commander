#!/usr/bin/env python3
"""
Create a macOS .app bundle for Total Commander Clone
This will make it appear in Applications and can be added to Dock
"""

import os
import shutil
import subprocess
from pathlib import Path
import plistlib

def create_app_bundle():
    """Create a complete macOS .app bundle"""
    
    # App configuration
    app_name = "Total Commander Clone"
    bundle_name = "TotalCommander.app"
    bundle_id = "com.totalcommander.clone"
    version = "1.0"
    
    print(f"Creating {bundle_name}...")
    
    # Create app bundle structure
    app_dir = Path(bundle_name)
    contents_dir = app_dir / "Contents"
    macos_dir = contents_dir / "MacOS"
    resources_dir = contents_dir / "Resources"
    
    # Clean up existing bundle
    if app_dir.exists():
        shutil.rmtree(app_dir)
        print("Removed existing app bundle")
    
    # Create directories
    macos_dir.mkdir(parents=True, exist_ok=True)
    resources_dir.mkdir(parents=True, exist_ok=True)
    print("Created app bundle directories")
    
    # Copy main script to Resources
    shutil.copy2("total_commander.py", resources_dir / "total_commander.py")
    print("Copied main script")
    
    # Create launcher script in MacOS
    launcher_script = f"""#!/bin/bash
# Total Commander Clone Launcher
cd "$(dirname "$0")/../Resources"
python3 total_commander.py
"""
    
    launcher_path = macos_dir / "TotalCommander"
    with open(launcher_path, 'w') as f:
        f.write(launcher_script)
    os.chmod(launcher_path, 0o755)
    print("Created launcher script")
    
    # Create Info.plist
    plist_data = {
        'CFBundleName': app_name,
        'CFBundleDisplayName': app_name,
        'CFBundleIdentifier': bundle_id,
        'CFBundleVersion': version,
        'CFBundleShortVersionString': version,
        'CFBundleExecutable': 'TotalCommander',
        'CFBundlePackageType': 'APPL',
        'CFBundleSignature': 'TCMD',
        'LSMinimumSystemVersion': '10.12',
        'NSHighResolutionCapable': True,
        'NSPrincipalClass': 'NSApplication',
        'NSAppleScriptEnabled': False,
        'LSEnvironment': {
            'PYTHONPATH': '$(dirname "$0")/../Resources'
        },
        'CFBundleDocumentTypes': [],
        'UTExportedTypeDeclarations': [],
        'CFBundleIconFile': 'TotalCommander.icns'
    }
    
    plist_path = contents_dir / "Info.plist"
    with open(plist_path, 'wb') as f:
        plistlib.dump(plist_data, f)
    print("Created Info.plist")
    
    # Create simple icon (text-based for now)
    create_simple_icon(resources_dir)
    
    return app_dir

def create_simple_icon(resources_dir):
    """Create a simple icon using Python"""
    try:
        # Try to create a simple icon programmatically
        icon_script = f"""#!/usr/bin/env python3
import tkinter as tk
from tkinter import font
import subprocess

# Create a simple icon image
root = tk.Tk()
root.withdraw()  # Hide the window

# Create canvas for icon
canvas = tk.Canvas(root, width=512, height=512, bg='#1e3a5f')

# Draw simple file manager icon
canvas.create_rectangle(50, 100, 250, 400, fill='#4a90e2', outline='white', width=3)
canvas.create_rectangle(262, 100, 462, 400, fill='#4a90e2', outline='white', width=3)

# Add folder icons
canvas.create_rectangle(80, 150, 150, 200, fill='#ffd700', outline='white')
canvas.create_rectangle(292, 150, 362, 200, fill='#ffd700', outline='white')

# Add text
try:
    big_font = font.Font(family='Helvetica', size=24, weight='bold')
    canvas.create_text(256, 50, text='TC', font=big_font, fill='white')
except:
    canvas.create_text(256, 50, text='TC', fill='white')

# Update and save (this would require additional libraries)
canvas.update()
root.quit()
"""
        
        # For now, just create a placeholder
        placeholder_icon = resources_dir / "TotalCommander.icns"
        with open(placeholder_icon, 'w') as f:
            f.write("# Placeholder icon file\n")
        print("Created placeholder icon")
        
    except Exception as e:
        print(f"Could not create icon: {e}")

def install_to_applications():
    """Install the app bundle to /Applications"""
    try:
        bundle_path = Path("TotalCommander.app")
        applications_path = Path("/Applications/TotalCommander.app")
        
        if applications_path.exists():
            shutil.rmtree(applications_path)
        
        shutil.copytree(bundle_path, applications_path)
        print(f"✅ Installed to {applications_path}")
        print("The app is now available in your Applications folder!")
        return True
        
    except PermissionError:
        print("❌ Permission denied. Try running with sudo:")
        print(f"sudo python3 {__file__}")
        return False
    except Exception as e:
        print(f"❌ Installation failed: {e}")
        return False

def create_desktop_shortcut():
    """Create a shortcut on Desktop"""
    try:
        desktop_path = Path.home() / "Desktop" / "Total Commander Clone.command"
        
        shortcut_script = f"""#!/bin/bash
cd "{Path.cwd()}"
python3 total_commander.py
"""
        
        with open(desktop_path, 'w') as f:
            f.write(shortcut_script)
        os.chmod(desktop_path, 0o755)
        
        print(f"✅ Created desktop shortcut: {desktop_path}")
        return True
        
    except Exception as e:
        print(f"❌ Desktop shortcut failed: {e}")
        return False

def main():
    print("🚀 Total Commander Clone - macOS Integration")
    print("=" * 50)
    
    # Create app bundle
    app_path = create_app_bundle()
    print(f"✅ Created app bundle: {app_path}")
    
    print("\n📱 Installation Options:")
    print("1. Install to Applications folder (requires admin)")
    print("2. Create desktop shortcut only")
    print("3. Both")
    print("4. Skip installation")
    
    choice = input("\nChoose option (1-4): ").strip()
    
    if choice == "1" or choice == "3":
        print("\n📁 Installing to Applications...")
        install_to_applications()
    
    if choice == "2" or choice == "3":
        print("\n🖥️  Creating desktop shortcut...")
        create_desktop_shortcut()
    
    print("\n🎉 Setup Complete!")
    print("\nHow to add to Dock:")
    print("1. Open Applications folder")
    print("2. Find 'Total Commander Clone' (or use desktop shortcut)")
    print("3. Right-click and select 'Keep in Dock'")
    print("   OR drag it to your Dock")
    
    print("\nHow to use:")
    print("• Double-click the app icon to launch")
    print("• Use Cmd+Space and type 'Total Commander' to find it")
    print("• Access from Applications folder")

if __name__ == "__main__":
    main()