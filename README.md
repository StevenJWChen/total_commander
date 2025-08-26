# Total Commander Clone for macOS

A dual-pane file manager inspired by Total Commander, built with Python and tkinter.

## Features

### Core Functionality
- **Dual-pane interface**: Left and right file panels for easy file management
- **File operations**: Copy (F5), Move (F6), Delete (F8), Create directory (F7)
- **File viewing**: Built-in text file viewer (F3) and system file opening (F4)
- **Navigation**: Click to navigate, type path directly, use .. to go up
- **Search**: Find files by pattern with wildcards support
- **Keyboard shortcuts**: Function keys for common operations

### Advanced Features
- **Tabbed interface**: Multiple directory tabs per pane for efficient navigation
- **Sorting**: Sort files by Name, Size, or Date (click column headers or use dropdown)
- **View modes**: Toggle between Detailed view and Brief view for compact listing
- **Quick filter**: Instant file filtering with Ctrl+S
- **Multi-rename tool**: Advanced batch file renaming with patterns and counters
- **Archive support**: Create and extract ZIP archives with full file browser
- **Font size adjustment**: Customizable font sizes (8pt-24pt) with keyboard shortcuts
- **Directory navigation**: Total Commander-style hotkeys and directory management
- **SMB/Network support**: Connect to SMB file servers and network shares
- **Cross-platform**: Works on macOS, Linux, and Windows

## Requirements

- Python 3.6 or higher
- tkinter (usually included with Python)

## Installation and Usage

1. Clone or download this repository
2. Run the application:
   ```bash
   python3 total_commander.py
   ```

## Keyboard Shortcuts

- **F3**: View selected file in built-in viewer
- **F4**: Edit/Open selected file with system default application
- **F5**: Copy selected files from active pane to inactive pane
- **F6**: Move selected files from active pane to inactive pane
- **F7**: Create new directory in active pane
- **F8**: Delete selected files
- **Tab**: Switch between left and right panes
- **Enter**: Navigate into directory or open file
- **Backspace**: Go to parent directory
- **Ctrl+D**: Change Directory dialog
- **Ctrl+H**: Directory Hotlist  
- **Ctrl+1-9**: Quick directory hotkeys
- **Ctrl+S**: Quick filter (instant file filtering)
- **Ctrl++/Ctrl+-**: Increase/Decrease font size
- **Ctrl+0**: Reset font size to default

## Usage Tips

### Basic Navigation
- **Double-click** files/folders to open them
- **Click the path bar** to type a path directly
- Use **wildcards** in search (e.g., `*.txt`, `file*`, `*pattern*`)
- The **active pane** is where operations will be performed
- File operations work between the two panes

### Sorting & Views
- **Click column headers** to sort by Name, Size, or Date
- **Click again** to reverse sort order
- Use **dropdown** to select sort criteria
- **Brief/Detailed button** toggles between view modes

### Directory Navigation (Total Commander Style)
- **Ctrl+D** - Change Directory dialog with directory tree browser
- **Ctrl+H** - Directory Hotlist for managing favorite directories  
- **Ctrl+1 to Ctrl+9** - Quick directory hotkeys (configurable)
- **Commands > Configure Directory Hotkeys** - Set up Ctrl+1-9 shortcuts
- **Add to Hotlist** - Save frequently used directories
- Directory hotlist saved to `~/.total_commander_hotlist.json`
- Directory hotkeys saved to `~/.total_commander_hotkeys.json`

### Font Size & Display
- **View > Font Size** - Choose from 8pt to 24pt font sizes
- **Ctrl++** - Increase font size 
- **Ctrl+-** - Decrease font size
- **Ctrl+0** - Reset to default font size (10pt)
- Font preferences saved to `~/.total_commander_settings.json`

### Essential Total Commander Features
- **Tabbed browsing** - Multiple directories per pane with "New Tab" button
- **Quick filter (Ctrl+S)** - Instant file filtering, type to find files quickly
- **Multi-rename tool** - Batch rename with patterns: [N]=name, [C]=counter, [E]=extension
- **Archive support** - Create ZIP archives or browse existing ones
- **Tools menu** - Directory comparison, synchronization, and archive management

### Network/SMB
- **Network > Connect to SMB** to mount network shares
- On **macOS**: Automatically mounts to `/Volumes/`
- On **Linux**: Provides mount command for manual setup
- On **Windows**: Uses UNC paths directly

## File Operations

- **Copy/Move**: Files are copied/moved from the active pane to the inactive pane's current directory
- **Delete**: Confirmation dialog before deletion
- **View**: Text files are displayed in a built-in viewer
- **Search**: Recursive search with pattern matching

## Compatibility

This application has been tested on macOS and should work on other Unix-like systems. On macOS, files are opened with the default system application using the `open` command.