from __future__ import annotations

import argparse
import getpass

from ...core.authorization import AuthorizationError
from ...core.exceptions import TimePunchError
from ...services import TimePunchService
from ...services.auth_service import AuthenticationError


def build_parser():
    parser = argparse.ArgumentParser(
        prog="time-punch",
        description="Portable time punch and employee management.",
    )
    parser.add_argument("--cli", action="store_true", help="Run the CLI.")
    parser.add_argument("--tui", action="store_true", help="Run the TUI.")
    parser.add_argument("--gui", action="store_true", help="Run the GUI.")
    parser.add_argument("--setup", action="store_true", help="Run first-run administrator setup.")
    parser.add_argument("--version", action="version", version="time-punch 0.1.0")

    sub = parser.add_subparsers(dest="command")

    employee = sub.add_parser("employee", help="Employee administration.")
    employee_sub = employee.add_subparsers(dest="employee_command")

    add = employee_sub.add_parser("add")
    add.add_argument("employee_number")
    add.add_argument("name")

    employee_sub.add_parser("list")

    activate = employee_sub.add_parser("activate")
    activate.add_argument("employee_id", type=int)

    deactivate = employee_sub.add_parser("deactivate")
    deactivate.add_argument("employee_id", type=int)

    for command in ("clock-in", "clock-out", "status", "history"):
        item = sub.add_parser(command)
        item.add_argument("employee_id", type=int)
        if command == "history":
            item.add_argument("--limit", type=int, default=100)

    return parser


def setup(service):
    print("First-run setup: create the first administrator.")
    username = input("Administrator username: ").strip()
    password = getpass.getpass("Password: ")
    confirmation = getpass.getpass("Confirm password: ")
    if password != confirmation:
        raise ValueError("Passwords do not match.")
    service.auth.bootstrap_admin(username, password)
    print("Administrator created.")


def login(service):
    if service.setup_required:
        setup(service)
        return
    username = input("Username: ").strip()
    password = getpass.getpass("Password: ")
    service.auth.login(username, password)


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    # No mode and no command means TUI.
    if args.tui or (
        not args.cli
        and not args.gui
        and args.command is None
        and not args.setup
    ):
        from ..tui.app import main as tui_main
        tui_main()
        return 0

    if args.gui:
        from ..gui.app import main as gui_main
        return gui_main()

    service = TimePunchService()

    try:
        if args.setup:
            if not service.setup_required:
                raise ValueError("Time Punch is already initialized.")
            setup(service)
            return 0

        if args.command == "employee":
            if args.employee_command is None:
                parser.error("employee requires add, list, activate, or deactivate")

            login(service)

            if args.employee_command == "add":
                employee = service.employees.create(
                    service.current_user,
                    args.employee_number,
                    args.name,
                )
                print(f"Created employee {employee.id}: {employee.name}")
            elif args.employee_command == "list":
                for employee in service.employees.list(service.current_user):
                    state = "active" if employee.active else "inactive"
                    print(
                        f"{employee.id}\t{employee.employee_number}"
                        f"\t{employee.name}\t{state}"
                    )
            else:
                active = args.employee_command == "activate"
                employee = service.employees.set_active(
                    service.current_user,
                    args.employee_id,
                    active,
                )
                print(
                    f"{'Activated' if active else 'Deactivated'} "
                    f"employee {employee.id}: {employee.name}"
                )
            return 0

        if args.command in {"clock-in", "clock-out", "status", "history"}:
            login(service)
            employee_id = args.employee_id

            if args.command == "clock-in":
                punch = service.punches.clock_in(employee_id)
                print(punch.timestamp.astimezone().isoformat())
            elif args.command == "clock-out":
                punch = service.punches.clock_out(employee_id)
                print(punch.timestamp.astimezone().isoformat())
            elif args.command == "status":
                print("CLOCKED IN" if service.punches.status(employee_id) else "CLOCKED OUT")
            else:
                for punch in service.punches.history(employee_id):
                    print(
                        f"{punch.id}\t{punch.punch_type.value}\t"
                        f"{punch.timestamp.astimezone().isoformat()}\t"
                        f"{punch.status.value}"
                    )
            return 0

        parser.print_help()
        return 0

    except (ValueError, TimePunchError, AuthorizationError, AuthenticationError) as exc:
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
