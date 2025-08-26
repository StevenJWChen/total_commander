#!/bin/bash
# Quick installer for Total Commander Clone on macOS

echo "🚀 Total Commander Clone - Quick macOS Setup"
echo "=============================================="

# Get current directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_NAME="Total Commander Clone"

# Method 1: Create .command file (easiest)
echo "📁 Creating .command launcher..."
cat > "$HOME/Desktop/$APP_NAME.command" << EOF
#!/bin/bash
cd "$SCRIPT_DIR"
python3 total_commander.py
EOF

chmod +x "$HOME/Desktop/$APP_NAME.command"
echo "✅ Created: ~/Desktop/$APP_NAME.command"

# Method 2: Create Automator app (if Automator is available)
if command -v automator >/dev/null 2>&1; then
    echo "🤖 Creating Automator app..."
    
    # Create automator script
    cat > /tmp/total_commander_automator.scpt << EOF
tell application "Automator"
    set myWorkflow to make new workflow with properties {name:"$APP_NAME"}
    tell myWorkflow
        set myAction to make new action with properties {name:"Run Shell Script"}
        tell myAction
            set value of setting "shell" to "/bin/bash"
            set value of setting "inputMethod" to 0
            set contents to "cd '$SCRIPT_DIR' && python3 total_commander.py"
        end tell
    end tell
    save myWorkflow in (path to applications folder as string) & "$APP_NAME.app"
    quit
end tell
EOF
    
    echo "📱 You can also create an Automator app:"
    echo "1. Open Automator"
    echo "2. Choose 'Application'"
    echo "3. Add 'Run Shell Script' action"
    echo "4. Paste: cd '$SCRIPT_DIR' && python3 total_commander.py"
    echo "5. Save to Applications folder as '$APP_NAME'"
fi

# Method 3: Create alias (symlink)
echo "🔗 Creating symbolic link..."
ln -sf "$SCRIPT_DIR/launch.sh" "$HOME/Desktop/Total Commander Clone Launcher"
echo "✅ Created: ~/Desktop/Total Commander Clone Launcher"

echo ""
echo "🎉 Installation Complete!"
echo ""
echo "💡 How to add to Dock and Launcher:"
echo ""
echo "Method 1 - Desktop Shortcut (.command file):"
echo "• Double-click '$APP_NAME.command' on Desktop to launch"
echo "• Drag it to Dock to keep permanently"
echo ""
echo "Method 2 - Applications Folder:"
echo "• Run: python3 create_macos_app.py"
echo "• This creates a proper .app bundle in Applications"
echo ""
echo "Method 3 - Spotlight Search:"
echo "• The .command file can be found with Cmd+Space"
echo "• Type 'Total Commander' to find it"
echo ""
echo "Method 4 - Finder Integration:"
echo "• Right-click any folder in Finder"
echo "• Choose 'Services' > 'Open with Total Commander' (after setup)"
echo ""
echo "🔧 Advanced Setup:"
echo "• Run 'python3 create_macos_app.py' for full integration"
echo "• Or manually copy to /Applications/ folder"
echo ""
echo "🚀 Ready to use! Double-click any shortcut to launch."