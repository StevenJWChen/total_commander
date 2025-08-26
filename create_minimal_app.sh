#!/bin/bash

# Create the most minimal possible .app that replicates launch.sh EXACTLY

echo "🔍 Creating Minimal .app Bundle (Exact launch.sh replica)"
echo "========================================================"

CURRENT_DIR="$(pwd)"
APP_NAME="TotalCommanderMinimal.app"

# Remove old version
rm -rf "$APP_NAME"

# Create minimal structure
mkdir -p "$APP_NAME/Contents/MacOS"

# Create the simplest possible Info.plist
cat > "$APP_NAME/Contents/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>launch</string>
    <key>CFBundleIdentifier</key>
    <string>com.totalcommander.minimal</string>
    <key>CFBundleName</key>
    <string>TotalCommanderMinimal</string>
</dict>
</plist>
EOF

# Create launcher that does EXACTLY what launch.sh does
cat > "$APP_NAME/Contents/MacOS/launch" << EOF
#!/bin/bash

# EXACT replica of launch.sh behavior
cd "$CURRENT_DIR"
python3 total_commander.py
EOF

chmod +x "$APP_NAME/Contents/MacOS/launch"

echo "✅ Created minimal app: $APP_NAME"

# Also create debug version
DEBUG_APP="TotalCommanderDebug.app"
rm -rf "$DEBUG_APP"
mkdir -p "$DEBUG_APP/Contents/MacOS"

cat > "$DEBUG_APP/Contents/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>debug</string>
    <key>CFBundleIdentifier</key>
    <string>com.totalcommander.debug</string>
    <key>CFBundleName</key>
    <string>TotalCommanderDebug</string>
</dict>
</plist>
EOF

cat > "$DEBUG_APP/Contents/MacOS/debug" << EOF
#!/bin/bash

echo "🔍 DEBUGGING .APP BUNDLE LAUNCH" > /tmp/tc_debug.log 2>&1
echo "Current dir: \$(pwd)" >> /tmp/tc_debug.log 2>&1
echo "Script dir: $CURRENT_DIR" >> /tmp/tc_debug.log 2>&1
echo "Files in script dir:" >> /tmp/tc_debug.log 2>&1
ls -la "$CURRENT_DIR" >> /tmp/tc_debug.log 2>&1
echo "Python path:" >> /tmp/tc_debug.log 2>&1
which python3 >> /tmp/tc_debug.log 2>&1
python3 --version >> /tmp/tc_debug.log 2>&1
echo "Environment:" >> /tmp/tc_debug.log 2>&1
env >> /tmp/tc_debug.log 2>&1
echo "==================" >> /tmp/tc_debug.log 2>&1

# Run debug script first
cd "$CURRENT_DIR"
python3 debug_app_vs_script.py >> /tmp/tc_debug.log 2>&1

echo "Debug info saved to /tmp/tc_debug.log"
echo "Now launching Total Commander..."

# Then launch normally
python3 total_commander.py
EOF

chmod +x "$DEBUG_APP/Contents/MacOS/debug"

echo "✅ Created debug app: $DEBUG_APP"
echo ""
echo "🧪 Testing options:"
echo "1. Test minimal: Double-click $APP_NAME"
echo "2. Test debug: Double-click $DEBUG_APP (saves debug to /tmp/tc_debug.log)"
echo "3. Compare with working: ./launch.sh"
echo ""
echo "📊 If minimal app fails, check debug log:"
echo "   cat /tmp/tc_debug.log"
echo ""
echo "🎯 The minimal app does EXACTLY what launch.sh does:"
echo "   cd '$CURRENT_DIR' && python3 total_commander.py"