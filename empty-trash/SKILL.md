---
name: empty-trash
description: Empty the system trash on macOS using AppleScript. Use when the user wants to clear deleted files, free up disk space, or perform a general cleanup.
---

# Empty Trash

This skill provides a simple command to empty the macOS system trash.

## Usage Guide

To empty the trash, execute the bundled shell script or run the AppleScript command directly.

### Using the script
```bash
bash scripts/empty_trash.sh
```

### Direct AppleScript command
```bash
osascript -e 'tell application "Finder" to empty trash'
```

## When to use
- When asked to "empty trash", "clear bin", or "delete deleted files".
- As part of a maintenance or storage cleanup workflow.
