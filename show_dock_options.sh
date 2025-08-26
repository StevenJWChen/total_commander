#!/bin/bash

# Show all available dock installation options for Total Commander

echo "🚀 Total Commander - Dock Options"
echo "=================================="
echo ""

echo "🎯 RECOMMENDED: Use existing app bundles"
echo "───────────────────────────────────────────"

# Check AppleScript version
if [[ -d "/Applications/Total Commander.app" ]]; then
    echo "✅ BEST OPTION: /Applications/Total Commander.app"
    echo "   • AppleScript version with best macOS integration"
    echo "   • Just drag it from Applications to Dock!"
    echo ""
else
    echo "❌ AppleScript version not found"
fi

# Check Python bundle version  
if [[ -d "/Applications/TotalCommander.app" ]]; then
    echo "✅ GOOD OPTION: /Applications/TotalCommander.app"
    echo "   • Python bundle version"
    echo "   • Just drag it from Applications to Dock!"
    echo ""
else
    echo "❌ Python bundle version not found"
fi

# Check script version
if [[ -d "$(pwd)/Total Commander (Script).app" ]]; then
    echo "✅ ALTERNATIVE: $(pwd)/Total Commander (Script).app"
    echo "   • Script-based launcher"
    echo "   • Drag it from this folder to Dock"
    echo ""
else
    echo "⚠️  Script version not found (run ./create_dock_launcher.sh to create)"
fi

echo "📋 QUICK DOCK INSTALLATION:"
echo "──────────────────────────────"
echo "1. Open Applications folder (⌘+Shift+A)"
echo "2. Find 'Total Commander.app' or 'TotalCommander.app'"  
echo "3. Drag it to your Dock"
echo "4. Right-click dock icon → Options → Keep in Dock"
echo ""

echo "🛠️  ALTERNATIVE OPTIONS:"
echo "─────────────────────────"
echo "• Run: ./install_to_dock_new.sh (guided installation)"
echo "• Run: ./create_dock_launcher.sh (create script version)"
echo "• Run: ./test_all_launchers.sh (see all available launchers)"
echo ""

echo "💡 SPOTLIGHT SEARCH:"
echo "───────────────────────"
echo "You can also find Total Commander by:"
echo "1. Press ⌘+Space (Spotlight)"
echo "2. Type 'Total Commander'"
echo "3. Press Enter to launch"
echo ""

echo "🎉 Any of these methods will work great!"
echo "   The AppleScript version is most Mac-like."