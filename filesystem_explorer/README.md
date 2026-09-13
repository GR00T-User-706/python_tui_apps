# Filesystem Explorer

A modular Textual TUI filesystem explorer for Termux.

## Layout

```text
filesystem_explorer/
├── filesystem_explorer.py
├── README.md
└── filesystem/
    ├── __init__.py
    ├── backend/
    │   ├── __init__.py
    │   └── filesystem.py
    ├── services/
    │   ├── __init__.py
    │   ├── executor.py
    │   ├── metadata.py
    │   ├── operations.py
    │   ├── tree.py
    │   └── viewer.py
    └── ui/
        ├── __init__.py
        └── app.py
```

## Run

```bash
python filesystem_explorer.py
```

Optionally provide a starting path:

```bash
python filesystem_explorer.py ~/storage/shared
```
