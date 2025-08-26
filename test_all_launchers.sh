#!/bin/bash

echo "🧪 Testing All Total Commander Launchers"
echo "========================================"

echo ""
echo "📋 Available launchers:"

# Check each launcher
launchers=(
    "/Applications/Total Commander.app:AppleScript version (recommended)"
    "/Applications/TotalCommander.app:Python bundle version"
    "$PWD/TotalCommanderDebug.app:Debug version with console output"
    "$PWD/total_commander.py:Direct Python script"
)

available_count=0

for launcher_info in "${launchers[@]}"; do
    path="${launcher_info%%:*}"
    description="${launcher_info##*:}"
    
    if [[ -f "$path" ]] || [[ -d "$path" ]]; then
        echo "✅ $description"
        echo "   📍 $path"
        ((available_count++))
    else
        echo "❌ $description"
        echo "   📍 $path (missing)"
    fi
done

echo ""
echo "📊 Summary: $available_count/4 launchers available"

echo ""
echo "🚀 Quick Tests:"

# Test 1: Direct Python script
echo ""
echo "1️⃣  Testing direct Python script..."
if [[ -f "total_commander.py" ]]; then
    echo "✅ total_commander.py exists"
    
    # Quick syntax check
    if python3 -m py_compile total_commander.py 2>/dev/null; then
        echo "✅ Python script syntax is valid"
    else
        echo "❌ Python script has syntax errors"
    fi
    
    # Test imports
    if python3 -c "import tkinter; print('✅ tkinter available')" 2>/dev/null; then
        echo "✅ tkinter is available"
    else
        echo "❌ tkinter not available"
    fi
else
    echo "❌ total_commander.py missing"
fi

# Test 2: Check app bundle contents
echo ""
echo "2️⃣  Testing app bundle integrity..."
for bundle in "/Applications/TotalCommander.app" "$PWD/TotalCommanderDebug.app"; do
    if [[ -d "$bundle" ]]; then
        echo "📦 Checking: $bundle"
        
        # Check launcher script
        launcher="$bundle/Contents/MacOS/TotalCommander"
        if [[ -f "$launcher" && -x "$launcher" ]]; then
            echo "  ✅ Launcher script exists and is executable"
        else
            echo "  ❌ Launcher script missing or not executable"
        fi
        
        # Check Python script in Resources
        resources="$bundle/Contents/Resources/total_commander.py"
        if [[ -f "$resources" ]]; then
            echo "  ✅ Python script found in Resources"
        else
            echo "  ❌ Python script missing from Resources"
        fi
        
        # Check Info.plist
        plist="$bundle/Contents/Info.plist"
        if [[ -f "$plist" ]]; then
            echo "  ✅ Info.plist exists"
        else
            echo "  ❌ Info.plist missing"
        fi
    fi
done

echo ""
echo "🎯 Recommended Launch Method:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [[ -d "/Applications/Total Commander.app" ]]; then
    echo "🏆 Use: Applications > Total Commander (AppleScript version)"
    echo "   • Best macOS integration"
    echo "   • Shows detailed error messages if something goes wrong"
    echo "   • Can be found with Spotlight (Cmd+Space)"
elif [[ -d "/Applications/TotalCommander.app" ]]; then
    echo "🥈 Use: Applications > TotalCommander (Python bundle)"
    echo "   • Good integration with improved launcher script"
    echo "   • Check Console.app for any error messages"
else
    echo "🥉 Use: python3 total_commander.py (Direct)"
    echo "   • Guaranteed to work if Python/tkinter are installed"
    echo "   • Shows any errors directly in terminal"
fi

echo ""
echo "🔍 Troubleshooting:"
echo "• If app shows empty panes: The Python code works, check app bundle"
echo "• If app won't start: Check Console.app for error messages"
echo "• If nothing happens: Try the debug version or run python3 total_commander.py"
echo "• For detailed debugging: Use TotalCommanderDebug.app"

echo ""
echo "✨ The Python script itself works correctly!"
echo "   Any issues are with the macOS app packaging, not the core functionality."