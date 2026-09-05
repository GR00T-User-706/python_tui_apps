# Time Punch

A portable, modular Python time-punch foundation.

## Architecture

Interfaces call services. Services call repositories. Repositories use SQLite.

```text
CLI / Textual TUI / future GUI / future API / kiosk
                         |
                         v
                  TimePunchService
                         |
                  +------+------+
                  |             |
           EmployeeService  PunchService
                  |             |
                  +------+------+
                         |
                    Repositories
                         |
                       SQLite
```

The business layer does not depend on Textual, Qt, Android, iOS, or device
hardware. Future interfaces can therefore reuse the same logic.

## Current foundation

- Employee records
- Clock in
- Clock out
- Current status
- Punch history
- Timezone-aware UTC storage
- Punch timestamp editing
- SQLite persistence
- CLI
- Textual TUI
- Automated tests
- Linux/macOS shell installer
- Windows PowerShell installer

## Intentionally not included yet

- PIN authentication
- Roles and permissions
- Audit log
- Payroll calculations
- Pay rates
- Pay periods
- Paycheck estimates
- Actual paycheck records
- Expense Tracker integration
- Network synchronization
- Kiosk/device authentication

Those belong above this stable foundation.

## Install

Linux/macOS:

```bash
./install.sh
```

Windows PowerShell:

```powershell
.\install.ps1
```

## Run

After installation:

```bash
.venv/bin/time-punch-tui
.venv/bin/time-punch --help
```

Windows:

```powershell
.\.venv\Scripts\time-punch-tui.exe
.\.venv\Scripts\time-punch.exe --help
```

## Data location

By default, the database is stored under:

```text
~/.time-punch/time_punch.db
```

Set `TIME_PUNCH_DATA_DIR` to use another location.

This is useful for kiosk deployments, shared storage, backups, or a future
server-backed implementation.

## Python package usage

```python
from time_punch.services import TimePunchService

app = TimePunchService()
employee = app.employees.create_employee("E001", "Jane Smith")
app.punches.clock_in(employee.id)
```

The same service can be called by any future frontend.
