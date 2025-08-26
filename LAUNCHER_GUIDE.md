# Total Commander Clone - macOS Launcher Guide

## ✅ **Fixed Installation - Multiple Options Available**

Your Total Commander Clone now has **multiple working launchers** for macOS:

---

## 🚀 **Available Launchers (in order of preference):**

### **1. AppleScript Application** ⭐ **RECOMMENDED**
- **Location**: `/Applications/Total Commander.app`
- **Launch**: Double-click in Applications or use Spotlight
- **Status**: ✅ **Native macOS integration, best compatibility**

### **2. Fixed Python App Bundle** 
- **Location**: `/Applications/TotalCommander.app`
- **Launch**: Double-click in Applications
- **Status**: ✅ **Proper Python environment setup**

### **3. Desktop Shortcuts**
- **Location**: `~/Desktop/Total Commander Clone.command`
- **Launch**: Double-click on Desktop
- **Status**: ✅ **Quick access, always visible**

### **4. Direct Launch Scripts**
- **debug_launch.sh**: Debug version with error output
- **launch.sh**: Original launcher script
- **simple_launcher.py**: Python-based launcher

---

## 📱 **How to Use:**

### **Method 1: Applications Folder** (Best)
1. Open **Finder** → **Applications**
2. Look for **"Total Commander"** (AppleScript version)
3. Double-click to launch

### **Method 2: Spotlight Search** (Fastest)
1. Press **`Cmd + Space`**
2. Type **"total commander"**
3. Press **Enter**

### **Method 3: Dock Integration**
1. Launch the app once (using Method 1 or 2)
2. Right-click the app icon in Dock
3. Choose **"Options" → "Keep in Dock"**

### **Method 4: Desktop Shortcut**
1. Double-click **"Total Commander Clone.command"** on Desktop

---

## 🔧 **Troubleshooting:**

### **If the app still doesn't show anything:**

1. **Test with debug launcher:**
   ```bash
   cd /Users/steven/projects/total_commander
   ./debug_launch.sh
   ```

2. **Check Python/tkinter installation:**
   ```bash
   python3 -c "import tkinter; print('tkinter works')"
   ```

3. **Check system permissions:**
   - Go to **System Preferences** → **Security & Privacy**
   - Allow Python/Terminal access if prompted

4. **Use the simple launcher:**
   ```bash
   python3 simple_launcher.py
   ```

### **If you see Python errors:**
- Make sure you have Python 3 with tkinter installed
- Try: `brew install python-tk` (if using Homebrew)

---

## 🎉 **Success Indicators:**

✅ **Working correctly if you see:**
- Dual-pane file manager window opens
- Left and right file browser panels
- Menu bar with File, View, Commands, etc.
- Toolbar with function key buttons (F3-F8)

❌ **Not working if:**
- Nothing happens when clicking app
- Error dialogs appear
- Terminal window opens but no GUI

---

## 📍 **File Locations:**

- **Main App**: `/Applications/Total Commander.app` (AppleScript)
- **Python App**: `/Applications/TotalCommander.app` (Python bundle)
- **Desktop Shortcut**: `~/Desktop/Total Commander Clone.command`
- **Source Code**: `/Users/steven/projects/total_commander/`

---

## 💡 **Quick Fix Commands:**

If you need to recreate everything:

```bash
cd /Users/steven/projects/total_commander

# Recreate app bundle
python3 fix_app_bundle.py

# Recreate AppleScript app
./create_applescript_app.sh

# Recreate desktop shortcuts
./install_to_dock.sh
```

---

## 🏆 **Recommended Setup:**

1. **Use AppleScript version** from Applications folder
2. **Add to Dock** for permanent access
3. **Keep desktop shortcut** as backup
4. **Use Spotlight search** for quick access

The AppleScript version typically works best because it handles macOS GUI activation properly!