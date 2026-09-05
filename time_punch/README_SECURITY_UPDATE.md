# Time Punch security/interface update

Copy the files in `time_punch/` over the matching files in the existing project.

Implemented:
- `time-punch` argument dispatch
- TUI as the default interface
- `--cli`, `--tui`, `--gui`, `--setup`, `--version`, `--help`
- direct TUI execution with `python -m time_punch.interfaces.tui.app`
- first-run detection
- first administrator bootstrap
- scrypt password hashing using the Python standard library
- authentication and role authorization
- employee management through the shared service layer
- authorized employee management in the TUI
- CLI administration/automation

Launcher:
```bash
printf '%s\n' '#!/data/data/com.termux/files/usr/bin/bash' 'cd "/data/data/com.termux/files/home/storage/shared/Github/GR00T-User-706/python_tui_apps/time_punch"' 'exec python -m time_punch "$@"' > "$PREFIX/bin/time-punch" && chmod +x "$PREFIX/bin/time-punch"
```

Usage:
```bash
time-punch
time-punch --tui
time-punch --cli employee list
time-punch --cli employee add "Jane Doe"
time-punch --setup
time-punch --version
time-punch --help
```

First launch creates the first administrator. The administrator is an application user, not automatically an employee.

Managers and administrators can manage employees. Ordinary employees cannot.

This is the initial security foundation. Production hardening still needs audit logs, password reset/change, failed-login throttling, user-management commands, punch-edit auditing, and kiosk/device authentication.
