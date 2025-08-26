#!/bin/bash
echo "🔍 Debug: Testing Total Commander Launch"
cd "$(dirname "$0")"

if [[ -f "total_commander.py" ]]; then
    echo "✅ Found total_commander.py"
    python3 total_commander.py
else
    echo "❌ total_commander.py not found"
    echo "Current directory: $(pwd)"
    ls -la
fi
