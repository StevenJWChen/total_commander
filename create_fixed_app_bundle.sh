#!/bin/bash

# Create a fixed app bundle that works exactly like launch.sh

echo "🔧 Creating Fixed Total Commander App Bundle"
echo "============================================"

CURRENT_DIR="$(pwd)"
APP_NAME="TotalCommanderFixed.app"

# Remove old version if exists
if [[ -d "$APP_NAME" ]]; then
    rm -rf "$APP_NAME"
    echo "🗑️  Removed old bundle"
fi

# Create app bundle structure
mkdir -p "$APP_NAME/Contents/MacOS"
mkdir -p "$APP_NAME/Contents/Resources"

# Create Info.plist
cat > "$APP_NAME/Contents/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>TotalCommander</string>
    <key>CFBundleIdentifier</key>
    <string>com.totalcommander.fixed</string>
    <key>CFBundleName</key>
    <string>Total Commander</string>
    <key>CFBundleDisplayName</key>
    <string>Total Commander (Fixed)</string>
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

# Create launcher script that works EXACTLY like launch.sh
cat > "$APP_NAME/Contents/MacOS/TotalCommander" << EOF
#!/bin/bash

# Total Commander Fixed Launcher
# This replicates the working launch.sh behavior exactly

# Go to the directory where the original total_commander.py is located
cd "$CURRENT_DIR"

# Launch exactly like launch.sh does
python3 total_commander.py
EOF

# Make launcher executable
chmod +x "$APP_NAME/Contents/MacOS/TotalCommander"

echo ""
echo "✅ Created: $APP_NAME"
echo ""
echo "🧪 Testing the new app bundle..."

# Test the app bundle
if [[ -x "$APP_NAME/Contents/MacOS/TotalCommander" ]]; then
    echo "✅ Launcher script is executable"
else
    echo "❌ Launcher script has issues"
fi

if [[ -f "$APP_NAME/Contents/Info.plist" ]]; then
    echo "✅ Info.plist created"
else
    echo "❌ Info.plist missing"
fi

echo ""
echo "📋 How to use:"
echo "1. Double-click '$APP_NAME' to test it"
echo "2. If it works, drag it to Applications folder"
echo "3. Drag from Applications to Dock"
echo ""
echo "🎯 This version should work exactly like launch.sh!"
echo "   It runs from the original directory with the same environment."