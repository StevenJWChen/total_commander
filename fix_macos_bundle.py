#!/usr/bin/env python3
"""
Fix macOS app bundle to properly run the Python GUI application
"""

import os
import shutil
import plistlib
from pathlib import Path

def fix_app_bundle():
    """Fix the macOS app bundle launcher script"""
    
    bundle_path = Path("TotalCommander.app")
    
    if not bundle_path.exists():
        print("❌ App bundle not found. Run auto_install.py first.")
        return False
    
    print("🔧 Fixing app bundle launcher...")
    
    # Create a better launcher script
    launcher_script = '''#!/bin/bash

# Total Commander Clone - macOS Launcher (Fixed)
# This ensures proper GUI activation and error handling

# Get the directory containing this script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RESOURCES_DIR="$SCRIPT_DIR/../Resources"

echo "🚀 Total Commander Clone - Starting..."
echo "📍 Script directory: $SCRIPT_DIR"
echo "📦 Resources directory: $RESOURCES_DIR"

# Change to resources directory
cd "$RESOURCES_DIR" || {
    echo "❌ Cannot find Resources directory"
    exit 1
}

# Check if Python script exists
if [[ ! -f "total_commander.py" ]]; then
    echo "❌ total_commander.py not found in Resources"
    ls -la
    exit 1
fi

echo "✅ Found total_commander.py"

# Find Python 3
PYTHON=""
for py_cmd in python3 /usr/bin/python3 /opt/homebrew/bin/python3 /usr/local/bin/python3; do
    if command -v "$py_cmd" &> /dev/null; then
        PYTHON="$py_cmd"
        echo "✅ Found Python: $PYTHON"
        break
    fi
done

if [[ -z "$PYTHON" ]]; then
    echo "❌ Python 3 not found"
    exit 1
fi

# Set up environment for GUI apps on macOS
export PYTHONPATH="$RESOURCES_DIR"

# For macOS GUI apps, ensure proper display
export DISPLAY="${DISPLAY:-:0}"

# Launch with proper environment
echo "🖥️  Launching Total Commander..."

# Use exec to replace the shell process
exec "$PYTHON" total_commander.py
'''
    
    launcher_path = bundle_path / "Contents/MacOS/TotalCommander"
    
    # Write the new launcher script
    with open(launcher_path, 'w') as f:
        f.write(launcher_script)
    
    # Make it executable
    os.chmod(launcher_path, 0o755)
    print("✅ Updated launcher script")
    
    # Update Info.plist for better macOS integration
    plist_path = bundle_path / "Contents/Info.plist"
    
    try:
        with open(plist_path, 'rb') as f:
            plist_data = plistlib.load(f)
        
        # Add better macOS integration settings
        plist_data.update({
            'LSBackgroundOnly': False,
            'LSUIElement': False,
            'NSRequiresAquaSystemAppearance': False,
            'NSHighResolutionCapable': True,
            'LSEnvironment': {
                'PYTHONPATH': '$APPDIR/Contents/Resources'
            }
        })
        
        with open(plist_path, 'wb') as f:
            plistlib.dump(plist_data, f)
        
        print("✅ Updated Info.plist")
        
    except Exception as e:
        print(f"⚠️  Could not update Info.plist: {e}")
    
    return True

def create_debug_app():
    """Create a debug version that shows console output"""
    
    debug_script = '''#!/bin/bash

# Debug launcher - shows all output in Console.app

echo "🔍 DEBUG: Total Commander Starting..."

# Redirect all output to system log so you can see it in Console.app
exec 1> >(logger -t "TotalCommander")
exec 2> >(logger -t "TotalCommander")

cd "$(dirname "$0")/../Resources"

echo "DEBUG: Working directory: $(pwd)"
echo "DEBUG: Files in directory:"
ls -la

if [[ -f "total_commander.py" ]]; then
    echo "DEBUG: Found total_commander.py"
    python3 total_commander.py
else
    echo "ERROR: total_commander.py not found"
fi
'''
    
    debug_bundle = Path("TotalCommanderDebug.app")
    
    if debug_bundle.exists():
        shutil.rmtree(debug_bundle)
    
    # Copy main bundle
    shutil.copytree("TotalCommander.app", debug_bundle)
    
    # Update launcher
    launcher_path = debug_bundle / "Contents/MacOS/TotalCommander"
    with open(launcher_path, 'w') as f:
        f.write(debug_script)
    os.chmod(launcher_path, 0o755)
    
    # Update plist
    plist_path = debug_bundle / "Contents/Info.plist"
    with open(plist_path, 'rb') as f:
        plist_data = plistlib.load(f)
    
    plist_data['CFBundleName'] = 'Total Commander Debug'
    plist_data['CFBundleDisplayName'] = 'Total Commander Debug'
    
    with open(plist_path, 'wb') as f:
        plistlib.dump(plist_data, f)
    
    print("✅ Created debug app bundle: TotalCommanderDebug.app")
    print("💡 Check Console.app for debug output when running")

def main():
    print("🔧 Total Commander - macOS App Bundle Fixer")
    print("=" * 50)
    
    # Fix main app bundle
    if fix_app_bundle():
        print("\n✅ App bundle fixed!")
    else:
        print("\n❌ Could not fix app bundle")
        return
    
    # Create debug version
    create_debug_app()
    
    # Install to Applications
    try:
        if Path("/Applications/TotalCommander.app").exists():
            shutil.rmtree("/Applications/TotalCommander.app")
        
        shutil.copytree("TotalCommander.app", "/Applications/TotalCommander.app")
        print("✅ Updated app in Applications folder")
        
    except PermissionError:
        print("⚠️  Need admin permissions to update Applications")
        print("💡 Manually drag TotalCommander.app to Applications")
    
    print("\n🎉 Fix Complete!")
    print("\n📱 Testing options:")
    print("1. Launch from Applications: TotalCommander")
    print("2. Debug version: Double-click TotalCommanderDebug.app")
    print("3. Check Console.app for any error messages")
    print("4. Direct test: python3 total_commander.py")
    
    print("\n💡 If GUI still doesn't show files:")
    print("• Open Console.app and search for 'TotalCommander'")
    print("• Look for Python error messages")
    print("• The debug version will show detailed startup info")

if __name__ == "__main__":
    main()