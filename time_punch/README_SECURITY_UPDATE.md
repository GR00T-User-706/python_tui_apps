# Time Punch security and interface update

This version preserves the existing SQLite repository architecture and adds:

- one `time-punch` argument dispatcher
- TUI as the default interface
- `--cli`, `--tui`, `--gui`, `--setup`, `--version`, `--help`
- direct TUI module execution
- first-run detection
- first administrator bootstrap
- scrypt password hashing
- authentication
- employee/manager/administrator roles
- authorization in the shared employee service
- authorized employee management in the TUI
- CLI administration and automation
- persistent application users in SQLite

The existing employee/punch schema and repository model are preserved.

The first administrator is an application user. It is not automatically an employee.

Production hardening still needs audit logs, password change/reset, failed-login throttling, user-management commands, and punch-edit auditing.
