from __future__ import annotations
import argparse, getpass
from ...services import TimePunchService
from ...core.authorization import AuthorizationError
from ...services.auth_service import AuthenticationError
from ...core.exceptions import TimePunchError

def parser():
    p = argparse.ArgumentParser(prog="time-punch", description="Time Punch")
    p.add_argument("--cli", action="store_true")
    p.add_argument("--tui", action="store_true")
    p.add_argument("--gui", action="store_true")
    p.add_argument("--setup", action="store_true")
    p.add_argument("--version", action="version", version="time-punch 0.1.0")
    s = p.add_subparsers(dest="command")
    e = s.add_parser("employee"); es = e.add_subparsers(dest="employee_command")
    a = es.add_parser("add"); a.add_argument("name"); a.add_argument("--number")
    es.add_parser("list")
    x = es.add_parser("activate"); x.add_argument("employee_id", type=int)
    x = es.add_parser("deactivate"); x.add_argument("employee_id", type=int)
    for name in ("clock-in", "clock-out", "status", "history"):
        x = s.add_parser(name); x.add_argument("employee_id", type=int)
        if name == "history": x.add_argument("--limit", type=int, default=100)
    return p

def setup(service):
    print("First-run setup: create the first administrator.")
    u = input("Administrator username: ").strip()
    p = getpass.getpass("Password: ")
    if p != getpass.getpass("Confirm password: "): raise ValueError("Passwords do not match.")
    service.auth.bootstrap_admin(u, p)
    print("Administrator created.")

def login(service):
    if service.setup_required:
        setup(service); return
    service.auth.login(input("Username: ").strip(), getpass.getpass("Password: "))

def main(argv=None):
    args = parser().parse_args(argv)
    if args.tui or (not args.cli and not args.gui and args.command is None and not args.setup):
        from ..tui.app import main as tui_main
        tui_main(); return 0
    if args.gui:
        from ..gui.app import main as gui_main
        return gui_main()
    service = TimePunchService()
    try:
        if args.setup:
            setup(service); return 0
        if args.command == "employee":
            login(service)
            if args.employee_command == "add":
                e = service.employees.create(service.current_user, args.name, args.number)
                print(f"Created employee {e.id}: {e.name}")
            elif args.employee_command == "list":
                for e in service.employees.list(service.current_user):
                    print(f"{e.id}\t{e.name}\t{e.employee_number or '-'}\t{'active' if e.active else 'inactive'}")
            elif args.employee_command in ("activate", "deactivate"):
                e = service.employees.set_active(service.current_user, args.employee_id, args.employee_command == "activate")
                print(f"{'Activated' if e.active else 'Deactivated'} employee {e.id}: {e.name}")
            else:
                parser().error("employee requires add, list, activate, or deactivate")
            return 0
        if args.command in ("clock-in", "clock-out", "status", "history"):
            login(service)
            eid = args.employee_id
            if args.command == "clock-in": print(service.punches.clock_in(eid).timestamp.astimezone().isoformat())
            elif args.command == "clock-out": print(service.punches.clock_out(eid).timestamp.astimezone().isoformat())
            elif args.command == "status": print("CLOCKED IN" if service.punches.status(eid) else "CLOCKED OUT")
            else:
                for p in service.punches.history(eid, args.limit): print(f"{p.id}\t{p.punch_type.value}\t{p.timestamp.astimezone().isoformat()}\t{p.status.value}")
            return 0
        parser().print_help(); return 0
    except (ValueError, TimePunchError, AuthorizationError, AuthenticationError) as exc:
        print(f"Error: {exc}")
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
