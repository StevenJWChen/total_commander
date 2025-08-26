#!/bin/bash

# GitHub Push Script for Total Commander Clone
# Based on patterns from other projects in /Users/steven/projects

set -e  # Exit on any error

echo "🚀 Pushing Total Commander Clone to GitHub"
echo "==========================================="
echo ""
echo "Repository: https://github.com/StevenJWChen/total_commander"
echo ""
echo "🔐 Using SSH authentication for GitHub"
echo ""
echo "⚠️  IMPORTANT: You need SSH key configured with GitHub"
echo ""
echo "If you don't have SSH key setup:"
echo "1. Generate SSH key: ssh-keygen -t ed25519 -C \"your_email@example.com\""
echo "2. Add to SSH agent: ssh-add ~/.ssh/id_ed25519"
echo "3. Copy public key: cat ~/.ssh/id_ed25519.pub"
echo "4. Add to GitHub: https://github.com/settings/ssh/new"
echo "5. Test connection: ssh -T git@github.com"
echo ""
read -p "Press Enter when your SSH key is configured with GitHub..."
echo ""

# Repository settings based on existing projects pattern
GITHUB_USERNAME="StevenJWChen"
REPO_NAME="total_commander"

# Initialize git repository if not already done
if [ ! -d ".git" ]; then
    echo "📁 Initializing git repository..."
    git init
    echo "✅ Git repository initialized"
else
    echo "✅ Git repository already exists"
fi

# Create .gitignore if it doesn't exist
if [ ! -f ".gitignore" ]; then
    echo "📝 Creating .gitignore..."
    cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# macOS
.DS_Store
.AppleDouble
.LSOverride
Icon?
._*
.DocumentRevisions-V100
.fseventsd
.Spotlight-V100
.TemporaryItems
.Trashes
.VolumeIcon.icns
.com.apple.timemachine.donotpresent
.AppleDB
.AppleDesktop
Network Trash Folder
Temporary Items
.apdisk

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Logs
*.log
test_output.log

# App bundles (optional - comment out if you want to include them)
*.app/

# User settings
.total_commander_*.json
EOF
    echo "✅ .gitignore created"
fi

# Add all files
echo "📦 Adding files to git..."
git add .

# Check if there are any changes to commit
if git diff --staged --quiet; then
    echo "ℹ️  No changes to commit"
else
    # Commit changes
    echo "💾 Committing changes..."
    git commit -m "Initial commit: Total Commander Clone for macOS

- Dual-pane file manager with tkinter GUI
- Multiple launcher options (AppleScript, Python bundle, command line)
- File operations: copy, move, delete, view, search
- Keyboard shortcuts (F3-F8)
- Tabbed interface and sorting options
- SMB/Network support
- Cross-platform compatibility

🤖 Generated with Claude Code

Co-Authored-By: Claude <noreply@anthropic.com>"
    echo "✅ Changes committed"
fi

# Add remote if it doesn't exist (using SSH)
REMOTE_URL="git@github.com:$GITHUB_USERNAME/$REPO_NAME.git"
if ! git remote get-url origin >/dev/null 2>&1; then
    echo "📡 Adding GitHub remote..."
    git remote add origin "$REMOTE_URL"
fi

# Test SSH connection to GitHub
echo "🔐 Testing SSH connection to GitHub..."
if ssh -T git@github.com 2>&1 | grep -q "successfully authenticated"; then
    echo "✅ SSH connection to GitHub successful"
else
    echo "⚠️  SSH connection test result:"
    ssh -T git@github.com || true
    echo ""
    echo "❗ If you see authentication errors above:"
    echo "   1. Make sure you have an SSH key: ls -la ~/.ssh/"
    echo "   2. Generate one if needed: ssh-keygen -t ed25519 -C \"your_email@example.com\""
    echo "   3. Add to GitHub: cat ~/.ssh/id_ed25519.pub"
    echo "   4. Test again: ssh -T git@github.com"
    echo ""
    echo -n "Continue anyway? (y/N): "
    read CONTINUE
    if [[ ! $CONTINUE =~ ^[Yy]$ ]]; then
        echo "❌ Aborted by user"
        exit 1
    fi
fi

# Make sure we're on the main branch
git branch -M main

# Check if repository exists on GitHub first
echo "📡 Checking if repository exists on GitHub..."
curl -s -o /dev/null -w "%{http_code}" https://github.com/$GITHUB_USERNAME/$REPO_NAME > /tmp/repo_check.txt
HTTP_CODE=$(cat /tmp/repo_check.txt)

if [ "$HTTP_CODE" != "200" ]; then
    echo ""
    echo "⚠️  Repository might not exist on GitHub yet!"
    echo ""
    echo "Please create the repository first:"
    echo "1. Go to: https://github.com/new"
    echo "2. Repository name: $REPO_NAME"
    echo "3. Description: Dual-pane file manager inspired by Total Commander for macOS, built with Python and tkinter"
    echo "4. Make it Public (recommended for open source)"
    echo "5. DO NOT initialize with README, .gitignore, or license (we have them)"
    echo "6. Click 'Create repository'"
    echo ""
    read -p "Press Enter after creating the repository..."
fi

# Push to GitHub
echo "⬆️  Pushing to GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ SUCCESS! Your Total Commander Clone has been pushed to GitHub"
    echo ""
    echo "🌐 View your repository at:"
    echo "   https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    echo ""
    echo "📋 What was uploaded:"
    echo "   🎯 Complete dual-pane file manager"
    echo "   🚀 Multiple macOS launchers (AppleScript, Python app bundles)"
    echo "   ⚡ Full file operations (copy, move, delete, view, search)"
    echo "   📱 Tabbed interface and advanced features"
    echo "   🔧 Archive support and SMB network connectivity"
    echo "   📚 Comprehensive documentation and launcher guide"
    echo ""
    echo "📈 Key Features:"
    echo "   • Dual-pane interface with F-key shortcuts"
    echo "   • Multiple view modes and sorting options"
    echo "   • Built-in text viewer and file search"
    echo "   • Directory hotkeys and navigation tools"
    echo "   • Cross-platform Python/tkinter implementation"
    echo ""
    echo "🎉 Ready for:"
    echo "   • macOS power users seeking Total Commander alternative"
    echo "   • File management automation and scripting"
    echo "   • Educational purposes for GUI development"
    echo ""
else
    echo ""
    echo "❌ Push failed. Please check your credentials and try again."
    echo ""
    echo "Troubleshooting:"
    echo "1. Make sure you created the repository on GitHub first"
    echo "2. Check your SSH key is configured: ssh -T git@github.com"
    echo "3. Verify SSH key is added to GitHub: https://github.com/settings/keys"
    echo "4. Make sure the repository name is: $REPO_NAME"
    echo "5. Try generating new SSH key if needed: ssh-keygen -t ed25519"
    echo ""
fi

# Display project stats
echo ""
echo "📊 Project Statistics:"
echo "   Files: $(find . -name '*.py' -o -name '*.md' -o -name '*.sh' | wc -l | tr -d ' ')"
echo "   Python files: $(find . -name '*.py' | wc -l | tr -d ' ')"
echo "   Documentation: $(find . -name '*.md' | wc -l | tr -d ' ')"
echo "   Shell scripts: $(find . -name '*.sh' | wc -l | tr -d ' ')"
echo "   App bundles: $(find . -name '*.app' -type d | wc -l | tr -d ' ')"
echo "   Lines of Python: $(find . -name '*.py' -exec cat {} \; | wc -l | tr -d ' ')"
echo ""