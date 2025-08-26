#!/usr/bin/env python3
"""
Fix and recreate the Total Commander app bundle
"""

import os
import shutil
import subprocess
from pathlib import Path
import plistlib

def create_fixed_app_bundle():
    """Create a working macOS .app bundle"""
    
    app_name = "Total Commander Clone"
    bundle_name = "TotalCommander.app"
    bundle_id = "com.totalcommander.clone"
    version = "1.0"
    
    print(f"🔧 Recreating {bundle_name}...")
    
    # Remove any existing bundle
    app_dir = Path(bundle_name)
    if app_dir.exists():
        shutil.rmtree(app_dir)
        print("Removed old bundle")
    
    # Create app bundle structure
    contents_dir = app_dir / "Contents"
    macos_dir = contents_dir / "MacOS"
    resources_dir = contents_dir / "Resources"
    
    # Create directories
    macos_dir.mkdir(parents=True, exist_ok=True)
    resources_dir.mkdir(parents=True, exist_ok=True)
    print("Created directory structure")
    
    # Copy main script to Resources
    if Path("total_commander.py").exists():
        shutil.copy2("total_commander.py", resources_dir / "total_commander.py")
        print("Copied Python script")
    else:
        print("❌ total_commander.py not found!")
        return None
    
    # Create improved launcher script
    launcher_script = '''#!/bin/bash

# Total Commander Clone Launcher
# Improved version with proper macOS handling

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
RESOURCES_DIR="$SCRIPT_DIR/../Resources"

# Change to Resources directory
cd "$RESOURCES_DIR"

# Set up environment
export PYTHONPATH="$RESOURCES_DIR"

# Function to show error dialog
show_error() {
    osascript -e "display dialog \\"$1\\" with title \\"Total Commander Clone\\" buttons {\\"OK\\"} default button \\"OK\\" with icon caution"
}

# Find Python 3
PYTHON=""
for py_path in python3 /usr/bin/python3 /opt/homebrew/bin/python3 /usr/local/bin/python3; do
    if command -v "$py_path" &> /dev/null; then
        PYTHON="$py_path"
        break
    fi
done

if [[ -z "$PYTHON" ]]; then
    show_error "Python 3 is required but not found. Please install Python 3."
    exit 1
fi

# Check if script exists
if [[ ! -f "total_commander.py" ]]; then
    show_error "total_commander.py not found in Resources directory."
    exit 1
fi

# Launch the application
exec "$PYTHON" total_commander.py 2>&1
'''
    
    launcher_path = macos_dir / "TotalCommander"
    with open(launcher_path, 'w') as f:
        f.write(launcher_script)
    os.chmod(launcher_path, 0o755)
    print("Created launcher script")
    
    # Create Info.plist with proper macOS integration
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
        'LSBackgroundOnly': False,
        'LSUIElement': False,
        'NSAppleEventsUsageDescription': 'Total Commander Clone needs access to run Python scripts.',
        'NSUserNotificationAlertStyle': 'alert'
    }
    
    plist_path = contents_dir / "Info.plist"
    with open(plist_path, 'wb') as f:
        plistlib.dump(plist_data, f)
    print("Created Info.plist")
    
    return app_dir

def reinstall_to_applications(app_dir):
    """Reinstall the fixed app bundle"""
    try:
        applications_path = Path("/Applications/TotalCommander.app")
        
        # Remove old version
        if applications_path.exists():
            shutil.rmtree(applications_path)
            print("Removed old version from Applications")
        
        # Install new version
        shutil.copytree(app_dir, applications_path)
        print("✅ Installed fixed version to Applications")
        
        return True
        
    except PermissionError:
        print("❌ Need admin permissions for Applications folder")
        print("💡 Manually drag TotalCommander.app to Applications")
        return False
    except Exception as e:
        print(f"❌ Installation error: {e}")
        return False

def create_debug_launcher():
    """Create a debug launcher to test the app"""
    debug_script = '''#!/bin/bash
echo "🔍 Debug: Testing Total Commander Launch"
cd "$(dirname "$0")"

if [[ -f "total_commander.py" ]]; then
    echo "✅ Found total_commander.py"
    python3 total_commander.py
else
    echo "❌ total_commander.py not found"
    echo "Current directory: $(pwd)"
    ls -la
fi
'''
    
    debug_path = Path("debug_launch.sh")
    with open(debug_path, 'w') as f:
        f.write(debug_script)
    os.chmod(debug_path, 0o755)
    print("Created debug launcher: debug_launch.sh")

def main():
    print("🚀 Total Commander Clone - App Bundle Fixer")
    print("=" * 50)
    
    # Create fixed app bundle
    app_dir = create_fixed_app_bundle()
    if not app_dir:
        return
    
    # Create debug launcher
    create_debug_launcher()
    
    # Try to reinstall
    print("\n📱 Installing to Applications...")
    success = reinstall_to_applications(app_dir)
    
    print("\n🎉 Fix Complete!")
    print("\n🧪 Testing options:")
    print("1. Run ./debug_launch.sh to test directly")
    print("2. Double-click TotalCommander.app in this folder")
    
    if success:
        print("3. Launch from Applications folder")
    else:
        print("3. Manually drag TotalCommander.app to Applications")
    
    print("\n💡 If still not working:")
    print("• Check Console.app for error messages")
    print("• Run debug_launch.sh to see Python errors")
    print("• Make sure Python 3 and tkinter are installed")

if __name__ == "__main__":
    main()