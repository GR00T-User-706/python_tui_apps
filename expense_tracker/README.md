# Expense Tracker

Personal income and expense tracking application for Termux.

## Architecture

The application is divided into a shared backend and three interfaces:

- `backend/` contains models, SQLite persistence, money handling, validation, and business logic.
- `cli/` provides command-line access.
- `tui/` provides the original Textual terminal interface.
- `gui/` contains the Termux:GUI Android interface adapter.
- `expense_tracker.py` is the compatibility entry point. With no interface selector it launches the original TUI behavior.
- `data/finance.db` remains the application database location.

## Commands

```text
expense_tracker.py
expense_tracker.py cli summary
expense_tracker.py cli list
expense_tracker.py cli add income 850
expense_tracker.py cli add expense 47.83 --category Groceries
expense_tracker.py cli delete 2
expense_tracker.py tui
expense_tracker.py gui
```

The CLI, TUI, and GUI all use the same `ExpenseTrackerService` and SQLite database. No interface owns business logic.
