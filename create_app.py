#!/usr/bin/env python3
"""
Create a macOS .app bundle for Total Commander Clone
Run this script to create a proper macOS application bundle
"""

import os
import plist
import shutil
from pathlib import Path

def create_app_bundle():
    app_name = "Total Commander Clone"
    bundle_name = f"{app_name.replace(' ', '')}.app"
    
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
    
    # Copy main script
    shutil.copy2("total_commander.py", macos_dir / "total_commander.py")
    
    # Create launcher script
    launcher_content = '''#!/bin/bash
cd "$(dirname "$0")"
python3 total_commander.py
'''
    launcher_path = macos_dir / app_name.replace(' ', '')
    with open(launcher_path, 'w') as f:
        f.write(launcher_content)
    os.chmod(launcher_path, 0o755)
    
    # Create Info.plist
    plist_content = {
        'CFBundleName': app_name,
        'CFBundleDisplayName': app_name,
        'CFBundleIdentifier': 'com.totalcommander.clone',
        'CFBundleVersion': '1.0',
        'CFBundleShortVersionString': '1.0',
        'CFBundleExecutable': app_name.replace(' ', ''),
        'CFBundlePackageType': 'APPL',
        'LSMinimumSystemVersion': '10.9',
        'NSHighResolutionCapable': True,
    }
    
    plist_path = contents_dir / "Info.plist"
    with open(plist_path, 'wb') as f:
        plist.dump(plist_content, f)
    
    print(f"Created {bundle_name} successfully!")
    print(f"You can now double-click {bundle_name} to launch the application")
    
    return bundle_name

if __name__ == "__main__":
    try:
        create_app_bundle()
    except ImportError:
        print("Note: plist module not available. Creating simple launcher instead.")
        print("You can still use ./launch.sh to run the application")