#!/bin/bash

# Test all created .app bundles to find the working one

echo "🧪 Testing All Total Commander .app Bundles"
echo "============================================"
echo ""

echo "📋 Available .app bundles:"
echo ""

apps=()
if [[ -d "TotalCommanderTerminal.app" ]]; then
    apps+=("TotalCommanderTerminal.app")
    echo "1. TotalCommanderTerminal.app - Opens Terminal, runs launch.sh"
fi

if [[ -d "TotalCommanderGUI.app" ]]; then
    apps+=("TotalCommanderGUI.app")
    echo "2. TotalCommanderGUI.app - GUI with context fixes"
fi

if [[ -d "TotalCommanderMinimal.app" ]]; then
    apps+=("TotalCommanderMinimal.app")
    echo "3. TotalCommanderMinimal.app - Minimal approach"
fi

if [[ -d "TotalCommanderDebug.app" ]]; then
    apps+=("TotalCommanderDebug.app")
    echo "4. TotalCommanderDebug.app - With debug logging"
fi

if [[ -d "TotalCommanderFixed.app" ]]; then
    apps+=("TotalCommanderFixed.app")
    echo "5. TotalCommanderFixed.app - Previous attempt"
fi

echo ""
echo "🎯 RECOMMENDED TESTING ORDER:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo ""
echo "1️⃣  FIRST: Test the working baseline"
echo "   ./launch.sh"
echo "   ↳ Verify directories show up correctly"

echo ""
echo "2️⃣  SECOND: Test Terminal version (should definitely work)"
echo "   Double-click: TotalCommanderTerminal.app"
echo "   ↳ Opens Terminal, runs launch.sh in same environment"

echo ""
echo "3️⃣  THIRD: Test GUI versions"
echo "   Try: TotalCommanderGUI.app, TotalCommanderMinimal.app"
echo "   ↳ See if directories show up"

echo ""
echo "4️⃣  DEBUG: If GUI versions fail"
echo "   Double-click: TotalCommanderDebug.app"
echo "   Then run: cat /tmp/tc_debug.log"

echo ""
echo "🔧 DIAGNOSIS:"
echo "━━━━━━━━━━━━━"
echo ""
echo "✅ If Terminal version works: GUI context issue"
echo "   → Use Terminal version for dock"
echo ""
echo "❌ If only launch.sh works: .app bundle issue"
echo "   → Use .command file approach"
echo ""
echo "📱 DOCK INSTALLATION:"
echo "━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Once you find a working .app:"
echo "1. Drag it to /Applications/"
echo "2. Drag from Applications to Dock"
echo "3. Right-click dock icon → 'Keep in Dock'"
echo ""
echo "OR use .command file:"
echo "1. Drag 'Total Commander.command' to Dock"
echo "2. Works exactly like launch.sh"

echo ""
echo "🚀 START TESTING:"
echo "Run: ./launch.sh (baseline)"
echo "Then try the .app bundles above!"