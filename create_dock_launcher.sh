#!/bin/bash

# Create a dock-friendly Total Commander launcher

echo "🚀 Creating Dock-Friendly Total Commander Launcher"
echo "=================================================="

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCK_APP="Total Commander (Script).app"

# Remove old version if exists
if [[ -d "$DOCK_APP" ]]; then
    rm -rf "$DOCK_APP"
    echo "🗑️  Removed old launcher"
fi

# Create app bundle structure
mkdir -p "$DOCK_APP/Contents/MacOS"
mkdir -p "$DOCK_APP/Contents/Resources"

# Create Info.plist
cat > "$DOCK_APP/Contents/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>TotalCommander</string>
    <key>CFBundleIdentifier</key>
    <string>com.totalcommander.script</string>
    <key>CFBundleName</key>
    <string>Total Commander</string>
    <key>CFBundleDisplayName</key>
    <string>Total Commander (Script)</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleSignature</key>
    <string>TCMD</string>
    <key>LSUIElement</key>
    <false/>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
EOF

# Create launcher script
cat > "$DOCK_APP/Contents/MacOS/TotalCommander" << EOF
#!/bin/bash

# Total Commander Dock Launcher
# This script launches Total Commander from the dock

echo "🚀 Launching Total Commander..."

# Get the directory where Total Commander is installed
TC_DIR="$SCRIPT_DIR"

# Change to Total Commander directory
cd "\$TC_DIR" || {
    echo "❌ Cannot find Total Commander directory: \$TC_DIR"
    exit 1
}

# Check if Python script exists
if [[ ! -f "total_commander.py" ]]; then
    echo "❌ total_commander.py not found in \$TC_DIR"
    exit 1
fi

# Find Python 3
PYTHON=""
for py_cmd in python3 /usr/bin/python3 /opt/homebrew/bin/python3 /usr/local/bin/python3; do
    if command -v "\$py_cmd" &> /dev/null; then
        PYTHON="\$py_cmd"
        break
    fi
done

if [[ -z "\$PYTHON" ]]; then
    echo "❌ Python 3 not found"
    exit 1
fi

echo "✅ Using Python: \$PYTHON"
echo "✅ Working directory: \$TC_DIR"

# Launch Total Commander
exec "\$PYTHON" total_commander.py
EOF

# Make launcher executable
chmod +x "$DOCK_APP/Contents/MacOS/TotalCommander"

# Copy Python script to Resources
cp total_commander.py "$DOCK_APP/Contents/Resources/"

echo ""
echo "✅ Created: $DOCK_APP"
echo ""
echo "📋 How to add to Dock:"
echo "1. Drag '$DOCK_APP' to your Applications folder (optional)"
echo "2. Drag '$DOCK_APP' to your Dock"
echo "3. Right-click on Dock icon > Options > Keep in Dock"
echo ""
echo "🎯 Alternative options (already available):"
echo "• Drag '/Applications/Total Commander.app' to Dock (AppleScript version)"
echo "• Drag '/Applications/TotalCommander.app' to Dock (Python bundle version)"
echo ""
echo "💡 The AppleScript version is recommended for best macOS integration!"