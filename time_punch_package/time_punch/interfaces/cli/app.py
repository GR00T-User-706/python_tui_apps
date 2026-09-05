import argparse
from datetime import datetime

from ...core.exceptions import TimePunchError
from ...services import TimePunchService

def build_parser():
    parser = argparse.ArgumentParser(prog="time-punch")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("employee-add")
    add.add_argument("employee_number")
    add.add_argument("name")

    sub.add_parser("employee-list")

    for command in ("clock-in", "clock-out", "status", "history"):
        item = sub.add_parser(command)
        item.add_argument("employee_id", type=int)

    edit = sub.add_parser("edit-punch")
    edit.add_argument("punch_id", type=int)
    edit.add_argument("timestamp", help="ISO-8601 timestamp including timezone")

    return parser

def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    app = TimePunchService()

    try:
        if args.command == "employee-add":
            employee = app.employees.create_employee(
                args.employee_number, args.name
            )
            print(
                f"Created employee {employee.id}: "
                f"{employee.name} [{employee.employee_number}]"
            )
        elif args.command == "employee-list":
            for employee in app.employees.list(include_inactive=True):
                state = "active" if employee.active else "inactive"
                print(
                    f"{employee.id}: {employee.name} "
                    f"[{employee.employee_number}] ({state})"
                )
        elif args.command == "clock-in":
            punch = app.punches.clock_in(args.employee_id)
            print(f"Clocked in: {punch.timestamp.isoformat()}")
        elif args.command == "clock-out":
            punch = app.punches.clock_out(args.employee_id)
            print(f"Clocked out: {punch.timestamp.isoformat()}")
        elif args.command == "status":
            punch = app.punches.status(args.employee_id)
            print("CLOCKED IN" if punch else "CLOCKED OUT")
            if punch:
                print(punch.timestamp.isoformat())
        elif args.command == "history":
            for punch in app.punches.history(args.employee_id):
                print(
                    f"{punch.id}: {punch.punch_type.value:9} "
                    f"{punch.timestamp.isoformat()}"
                )
        elif args.command == "edit-punch":
            punch = app.punches.edit_punch(
                args.punch_id, datetime.fromisoformat(args.timestamp)
            )
            print(f"Updated punch {punch.id}: {punch.timestamp.isoformat()}")
    except TimePunchError as exc:
        parser.error(str(exc))

if __name__ == "__main__":
    main()
