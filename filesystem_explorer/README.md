# Filesystem Explorer

A modular two-pane Textual file manager for Termux and Linux.

## Features

- Directory tree navigation with safe rebuilds.
- Parent, home, and filesystem-root jumps.
- Direct path entry from the path bar.
- Hidden-file toggle.
- Name, size, and modified-time sorting.
- Symlink markers.
- File metadata and directory content counts.
- UTF-8 file preview.
- Termux clipboard integration for copying paths.
- Live status bar showing location and active view settings.
- Refresh without destroying the application state.

## Run

`python filesystem_explorer.py [PATH]`

## Keys

| Key | Action |
|---|---|
| Enter | Open directory / preview file |
| Backspace | Parent directory |
| H | Home |
| G | Filesystem root |
| . | Toggle hidden files |
| S | Cycle sort mode |
| C | Copy selected path |
| R | Refresh |
| Tab | Move focus |
| Q | Quit |

The path bar also accepts absolute paths and shell-style `~` expansion. Invalid paths are rejected without changing the current location.
