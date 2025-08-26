#!/bin/bash

# Create an app that launches in Terminal (like launch.sh does)

echo "📱 Creating Terminal-Based .app Bundle"
echo "======================================"

CURRENT_DIR="$(pwd)"
APP_NAME="TotalCommanderTerminal.app"

rm -rf "$APP_NAME"
mkdir -p "$APP_NAME/Contents/MacOS"

cat > "$APP_NAME/Contents/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>terminal_launch</string>
    <key>CFBundleIdentifier</key>
    <string>com.totalcommander.terminal</string>
    <key>CFBundleName</key>
    <string>Total Commander (Terminal)</string>
    <key>LSUIElement</key>
    <false/>
</dict>
</plist>
EOF

# Create launcher that opens Terminal and runs the script there
cat > "$APP_NAME/Contents/MacOS/terminal_launch" << EOF
#!/bin/bash

# Launch Total Commander in Terminal (exactly like when you run ./launch.sh)
osascript << 'APPLESCRIPT'
tell application "Terminal"
    activate
    do script "cd '$CURRENT_DIR' && ./launch.sh"
end tell
APPLESCRIPT
EOF

chmod +x "$APP_NAME/Contents/MacOS/terminal_launch"

echo "✅ Created: $APP_NAME"
echo ""
echo "🖥️  This app will:"
echo "1. Open Terminal"
echo "2. Run: cd '$CURRENT_DIR' && ./launch.sh"
echo "3. Total Commander launches in the SAME context as manual launch"
echo ""
echo "💡 This guarantees the exact same environment as your working launch.sh!"
echo ""

# Also create a version that tries to fix the GUI context issue
GUI_APP="TotalCommanderGUI.app" 
rm -rf "$GUI_APP"
mkdir -p "$GUI_APP/Contents/MacOS"

cat > "$GUI_APP/Contents/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>gui_launch</string>
    <key>CFBundleIdentifier</key>
    <string>com.totalcommander.gui</string>
    <key>CFBundleName</key>
    <string>Total Commander (GUI Fixed)</string>
    <key>LSUIElement</key>
    <false/>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
EOF

cat > "$GUI_APP/Contents/MacOS/gui_launch" << EOF
#!/bin/bash

# Fix macOS GUI app context issues
export DISPLAY=:0
export PYTHONDONTWRITEBYTECODE=1

# Ensure we're in the right directory
cd "$CURRENT_DIR"

# Launch with proper GUI context
exec python3 total_commander.py
EOF

chmod +x "$GUI_APP/Contents/MacOS/gui_launch"

echo "✅ Created: $GUI_APP (attempts to fix GUI context)"
echo ""
echo "🎯 Test these in order:"
echo "1. $APP_NAME (Terminal-based - guaranteed to work)"
echo "2. $GUI_APP (GUI with context fixes)"
echo "3. TotalCommanderMinimal.app (minimal approach)"
echo "4. TotalCommanderDebug.app (with debug logging)"
echo ""
echo "📋 If Terminal version works but others don't, it's a macOS GUI context issue."