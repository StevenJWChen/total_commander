#!/usr/bin/env python3
"""
Automatic installer for Total Commander Clone on macOS
Creates app bundle and installs without user prompts
"""

import os
import shutil
import subprocess
from pathlib import Path
import plistlib

def create_app_bundle():
    """Create a complete macOS .app bundle"""
    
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
    
    # Create directories
    macos_dir.mkdir(parents=True, exist_ok=True)
    resources_dir.mkdir(parents=True, exist_ok=True)
    
    # Copy main script to Resources
    shutil.copy2("total_commander.py", resources_dir / "total_commander.py")
    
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
    }
    
    plist_path = contents_dir / "Info.plist"
    with open(plist_path, 'wb') as f:
        plistlib.dump(plist_data, f)
    
    print("✅ Created app bundle")
    return app_dir

def install_to_applications():
    """Install the app bundle to /Applications"""
    try:
        bundle_path = Path("TotalCommander.app")
        applications_path = Path("/Applications/TotalCommander.app")
        
        if applications_path.exists():
            shutil.rmtree(applications_path)
        
        shutil.copytree(bundle_path, applications_path)
        print(f"✅ Installed to /Applications/")
        return True
        
    except PermissionError:
        print("❌ Permission denied for /Applications/")
        print("💡 You can drag TotalCommander.app to Applications manually")
        return False
    except Exception as e:
        print(f"❌ Installation failed: {e}")
        return False

def main():
    print("🚀 Total Commander Clone - Auto Installer")
    print("=" * 45)
    
    # Create app bundle
    app_path = create_app_bundle()
    
    # Try to install to Applications
    print("\n📁 Installing to Applications folder...")
    success = install_to_applications()
    
    print("\n🎉 Setup Complete!")
    print("\n📱 How to use:")
    
    if success:
        print("• Open Applications folder and double-click 'TotalCommander'")
        print("• Or use Spotlight (Cmd+Space) and search 'Total Commander'")
        print("• Drag from Applications to Dock to add to Dock permanently")
    else:
        print("• Drag 'TotalCommander.app' from this folder to Applications")
        print("• Then double-click it in Applications to launch")
        print("• Use Spotlight (Cmd+Space) to search for it")
    
    print("\n🔧 Alternative methods:")
    print("• Use the desktop shortcut created by install_to_dock.sh")
    print("• Run ./launch.sh directly from this folder")
    
    print(f"\n📍 App bundle created: {app_path.resolve()}")

if __name__ == "__main__":
    main()