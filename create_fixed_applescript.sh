#!/bin/bash

# Create improved AppleScript application for Total Commander

echo "🍎 Creating improved AppleScript application..."

SCRIPT_PATH="$(pwd)/total_commander.py"
WORK_DIR="$(pwd)"

# Create AppleScript with better error handling
cat > /tmp/total_commander_fixed.scpt << EOF
#!/usr/bin/osascript

-- Total Commander Clone AppleScript Launcher (Fixed)
-- This version provides better error handling and debugging

on run
    try
        -- Get the working directory and script path
        set workDir to "$WORK_DIR"
        set scriptPath to "$SCRIPT_PATH"
        
        -- Debug: Show what we're trying to run
        log "Starting Total Commander Clone..."
        log "Working directory: " & workDir
        log "Script path: " & scriptPath
        
        -- Change to working directory and run with output redirection
        set shellCommand to "cd '" & workDir & "' && python3 total_commander.py 2>&1"
        
        -- Run in background but capture errors
        do shell script shellCommand
        
    on error errorMessage number errorNumber
        -- Show detailed error information
        set errorDetails to "Total Commander failed to start:" & return & return & "Error: " & errorMessage & return & "Error Code: " & errorNumber & return & return & "Troubleshooting:" & return & "• Make sure Python 3 is installed" & return & "• Try running 'python3 total_commander.py' in Terminal" & return & "• Check if tkinter is available"
        
        display dialog errorDetails with title "Total Commander Error" buttons {"OK"} default button "OK" with icon caution giving up after 30
    end try
end run
EOF

echo "✅ Created improved AppleScript"

# Remove old version
if [[ -d "Total Commander.app" ]]; then
    rm -rf "Total Commander.app"
    echo "🗑️  Removed old AppleScript app"
fi

# Compile new version
echo "📱 Compiling improved AppleScript app..."
osacompile -o "Total Commander.app" /tmp/total_commander_fixed.scpt

if [[ -d "Total Commander.app" ]]; then
    echo "✅ Created: Total Commander.app (AppleScript)"
    
    # Install to Applications
    if cp -r "Total Commander.app" "/Applications/" 2>/dev/null; then
        echo "✅ Installed improved version to /Applications/"
    else
        echo "💡 Manually drag 'Total Commander.app' to Applications"
    fi
    
    echo ""
    echo "🎉 Improved AppleScript Application Created!"
    echo ""
    echo "🔧 This version includes:"
    echo "• Better error handling and reporting"
    echo "• Detailed error messages if startup fails"
    echo "• Automatic timeout for error dialogs"
    echo "• Logging for debugging"
    echo ""
    echo "💡 If you see an error dialog, it will tell you exactly what's wrong!"
    
else
    echo "❌ Failed to create AppleScript application"
    echo "💡 Try using the Python bundle version instead"
fi

# Clean up
rm -f /tmp/total_commander_fixed.scpt

echo ""
echo "📋 Available launcher options:"
echo "1. Applications/Total Commander.app (AppleScript - best for most users)"
echo "2. Applications/TotalCommander.app (Python bundle)"  
echo "3. TotalCommanderDebug.app (Debug version with console output)"
echo "4. Direct: python3 total_commander.py"