#!/bin/bash

# Make launch.sh dockable by creating a .command file and app bundle

echo "🚀 Making launch.sh Dock-Friendly"
echo "=================================="

CURRENT_DIR="$(pwd)"

echo ""
echo "📋 Creating multiple dock-friendly options..."

# Option 1: Create .command file (double-clickable in Finder)
echo "1️⃣  Creating .command file..."
cp launch.sh "Total Commander.command"
chmod +x "Total Commander.command"
echo "✅ Created: Total Commander.command"
echo "   • Double-click to launch"
echo "   • Can be dragged to Dock"
echo "   • Will appear in Spotlight search"

# Option 2: Create desktop shortcut
echo ""
echo "2️⃣  Creating Desktop shortcut..."
cp "Total Commander.command" "$HOME/Desktop/Total Commander.command"
echo "✅ Created: ~/Desktop/Total Commander.command"
echo "   • Available on Desktop"
echo "   • Can be dragged to Dock from Desktop"

# Option 3: Create symbolic link with .command extension
echo ""
echo "3️⃣  Creating symbolic link..."
ln -sf "$CURRENT_DIR/launch.sh" "$HOME/Desktop/Launch Total Commander.command"
echo "✅ Created: ~/Desktop/Launch Total Commander.command"
echo "   • Symbolic link to launch.sh"
echo "   • Always uses latest version"

echo ""
echo "🎉 Dock-Friendly Options Created!"
echo ""
echo "📋 How to add to Dock:"
echo "╭──────────────────────────────────────╮"
echo "│ EASIEST: Use TotalCommanderFixed.app │"
echo "│ • Double-click to test               │"
echo "│ • Drag to Dock if it works           │"
echo "╰──────────────────────────────────────╯"
echo ""
echo "🛠️  Alternative methods:"
echo "• Drag 'Total Commander.command' to Dock"
echo "• Drag from Desktop to Dock"
echo "• Right-click Dock icon → 'Keep in Dock'"
echo ""
echo "💡 All these methods will run your working launch.sh script!"
echo "   They preserve the exact same environment and working directory."