#!/bin/bash

# Create AppleScript application for Total Commander
# This method works better with macOS integration

APP_NAME="Total Commander"
SCRIPT_PATH="$(pwd)/total_commander.py"

echo "🍎 Creating AppleScript application..."

# Create AppleScript
cat > /tmp/total_commander.scpt << EOF
#!/usr/bin/osascript

-- Total Commander Clone AppleScript Launcher
-- This ensures proper macOS GUI integration

on run
    try
        set scriptPath to "$SCRIPT_PATH"
        set scriptDir to "$(pwd)"
        
        -- Change to script directory and run
        do shell script "cd '" & scriptDir & "' && python3 total_commander.py > /dev/null 2>&1 &"
        
    on error errorMessage
        display dialog "Error launching Total Commander: " & errorMessage with title "Total Commander" buttons {"OK"} default button "OK" with icon caution
    end try
end run
EOF

echo "✅ Created AppleScript"

# Compile to application
echo "📱 Compiling to .app bundle..."
osacompile -o "$APP_NAME.app" /tmp/total_commander.scpt

if [[ -d "$APP_NAME.app" ]]; then
    echo "✅ Created: $APP_NAME.app"
    
    # Try to copy to Applications
    if cp -r "$APP_NAME.app" "/Applications/" 2>/dev/null; then
        echo "✅ Installed to /Applications/"
    else
        echo "💡 Manually drag '$APP_NAME.app' to Applications"
    fi
    
    echo ""
    echo "🎉 AppleScript Application Created!"
    echo "• Double-click '$APP_NAME.app' to launch"
    echo "• Add to Dock by dragging from Applications"
    echo "• Find with Spotlight (Cmd+Space)"
    
else
    echo "❌ Failed to create AppleScript application"
fi

# Clean up
rm -f /tmp/total_commander.scpt