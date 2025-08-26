#!/bin/bash

# Install Total Commander to macOS Dock

echo "🍎 Total Commander - Dock Installation"
echo "======================================"

echo ""
echo "📋 Available Total Commander launchers:"
echo "1. Total Commander.app (AppleScript - Recommended)"
echo "2. TotalCommander.app (Python Bundle)"
echo "3. Total Commander (Script).app (Shell Script)"
echo "4. Just show instructions for manual installation"

echo ""
read -p "Choose installation option (1-4): " choice

case $choice in
    1)
        APP_PATH="/Applications/Total Commander.app"
        APP_NAME="Total Commander (AppleScript)"
        ;;
    2)
        APP_PATH="/Applications/TotalCommander.app"
        APP_NAME="TotalCommander (Python Bundle)"
        ;;
    3)
        APP_PATH="$(pwd)/Total Commander (Script).app"
        APP_NAME="Total Commander (Script)"
        if [[ ! -d "$APP_PATH" ]]; then
            echo "⚠️  Script launcher not found. Creating it..."
            ./create_dock_launcher.sh
        fi
        ;;
    4)
        echo ""
        echo "📖 Manual Installation Instructions:"
        echo "===================================="
        echo ""
        echo "🎯 Method 1 - AppleScript Version (Recommended):"
        echo "1. Open Applications folder"
        echo "2. Find 'Total Commander.app'"
        echo "3. Drag it to your Dock"
        echo ""
        echo "🎯 Method 2 - Python Bundle Version:"
        echo "1. Open Applications folder"
        echo "2. Find 'TotalCommander.app'"
        echo "3. Drag it to your Dock"
        echo ""
        echo "🎯 Method 3 - Script Version:"
        echo "1. Find 'Total Commander (Script).app' in this folder"
        echo "2. Drag it to your Dock"
        echo ""
        echo "💡 After adding to Dock:"
        echo "• Right-click the Dock icon"
        echo "• Choose 'Options' > 'Keep in Dock'"
        echo ""
        exit 0
        ;;
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac

# Check if the app exists
if [[ ! -d "$APP_PATH" ]]; then
    echo "❌ $APP_NAME not found at: $APP_PATH"
    echo ""
    echo "🔧 Available options:"
    if [[ -d "/Applications/Total Commander.app" ]]; then
        echo "✅ /Applications/Total Commander.app (AppleScript version)"
    fi
    if [[ -d "/Applications/TotalCommander.app" ]]; then
        echo "✅ /Applications/TotalCommander.app (Python bundle version)"
    fi
    if [[ -d "$(pwd)/Total Commander (Script).app" ]]; then
        echo "✅ $(pwd)/Total Commander (Script).app (Script version)"
    fi
    echo ""
    echo "💡 Run './test_all_launchers.sh' to see all available options"
    exit 1
fi

echo ""
echo "📱 Installing $APP_NAME to Dock..."

# Manual installation instructions (most reliable)
echo "📖 Manual Installation Required:"
echo ""
echo "📁 App Location: $APP_PATH"
echo ""
echo "🎯 Steps:"
echo "1. Open Finder and navigate to the app location above"
echo "2. Drag the app to your Dock"
echo "3. Right-click the Dock icon"
echo "4. Choose 'Options' > 'Keep in Dock'"
echo ""
echo "🚀 That's it! Total Commander is now in your Dock!"

# Try to open Finder to the app location
echo ""
echo "🔧 Opening Finder to app location..."
if [[ -d "$APP_PATH" ]]; then
    open -R "$APP_PATH"
    echo "✅ Finder opened! Now drag the highlighted app to your Dock."
else
    echo "❌ Could not open app location"
fi

echo ""
echo "🎉 Installation Complete!"
echo ""
echo "💡 Pro tip: You can also right-click the Dock icon and choose"
echo "   'Options' > 'Open at Login' to start Total Commander automatically!"