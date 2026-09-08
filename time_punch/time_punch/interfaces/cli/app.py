from __future__ import annotations

import argparse
import getpass

from ...core.authorization import AuthorizationError, Role
from ...core.exceptions import TimePunchError
from ...services import TimePunchService
from ...services.auth_service import AuthenticationError


def build_parser():
    parser = argparse.ArgumentParser(
        prog="time-punch",
        description="Portable time punch and employee management.",
    )

    parser.add_argument(
        "--cli",
        action="store_true",
        help="Run the interactive CLI.",
    )

    parser.add_argument(
        "--tui",
        action="store_true",
        help="Run the TUI.",
    )

    parser.add_argument(
        "--gui",
        action="store_true",
        help="Run the GUI.",
    )

    parser.add_argument(
        "--setup",
        action="store_true",
        help="Run first-run administrator setup.",
    )

    parser.add_argument(
        "--version",
        action="version",
        version="time-punch 0.1.0",
    )

    sub = parser.add_subparsers(
        dest="command"
    )

    employee = sub.add_parser(
        "employee",
        help="Employee administration.",
    )

    employee_sub = employee.add_subparsers(
        dest="employee_command"
    )

    add = employee_sub.add_parser(
        "add",
        help="Create employee and login.",
    )

    add.add_argument(
        "employee_number"
    )

    add.add_argument(
        "name"
    )

    add.add_argument(
        "--role",
        choices=(
            "employee",
            "manager",
        ),
        default="employee",
    )

    employee_sub.add_parser(
        "list"
    )

    edit = employee_sub.add_parser(
        "edit"
    )

    edit.add_argument(
        "employee_id",
        type=int,
    )

    edit.add_argument(
        "employee_number"
    )

    edit.add_argument(
        "name"
    )

    activate = employee_sub.add_parser(
        "activate"
    )

    activate.add_argument(
        "employee_id",
        type=int,
    )

    deactivate = employee_sub.add_parser(
        "deactivate"
    )

    deactivate.add_argument(
        "employee_id",
        type=int,
    )

    delete = employee_sub.add_parser(
        "delete"
    )

    delete.add_argument(
        "employee_id",
        type=int,
    )

    login = employee_sub.add_parser(
        "login"
    )

    login.add_argument(
        "employee_id",
        type=int,
    )

    account = sub.add_parser(
        "account",
        help="Administrator account management.",
    )

    account_sub = account.add_subparsers(
        dest="account_command"
    )

    account_sub.add_parser(
        "list"
    )

    account_activate = account_sub.add_parser(
        "activate"
    )

    account_activate.add_argument(
        "user_id",
        type=int,
    )

    account_deactivate = account_sub.add_parser(
        "deactivate"
    )

    account_deactivate.add_argument(
        "user_id",
        type=int,
    )

    for command in (
        "clock-in",
        "clock-out",
        "status",
        "history",
    ):
        item = sub.add_parser(command)

        item.add_argument(
            "employee_id",
            type=int,
            nargs="?",
        )

        if command == "history":
            item.add_argument(
                "--limit",
                type=int,
                default=100,
            )

    return parser


def setup(service):
    print(
        "First-run setup: create administrator."
    )

    username = input(
        "Administrator username: "
    ).strip()

    password = getpass.getpass(
        "Password: "
    )

    confirmation = getpass.getpass(
        "Confirm password: "
    )

    if password != confirmation:
        raise ValueError(
            "Passwords do not match."
        )

    service.auth.bootstrap_admin(
        username,
        password,
    )

    print(
        "Administrator created."
    )


def administrator_login(service):
    username = input(
        "Username: "
    ).strip()

    password = getpass.getpass(
        "Password: "
    )

    service.auth.login(
        username,
        password,
    )


def employee_login(service):
    employee_id = int(
        input(
            "Employee ID: "
        )
    )

    pin = getpass.getpass(
        "4-digit PIN: "
    )

    service.auth.login_employee(
        employee_id,
        pin,
    )


def interactive_cli(service):
    if service.setup_required:
        setup(service)

    else:
        administrator_login(service)

    while True:
        user = service.current_user

        print()
        print(
            f"Logged in as: "
            f"{user.username} "
            f"({user.role.value})"
        )

        print()
        print("1. Clock In")
        print("2. Clock Out")
        print("3. Status")
        print("4. History")

        if user.is_manager:
            print("5. Employee Management")

        if user.is_admin:
            print("6. Account Management")

        print("L. Logout")
        print("Q. Quit")

        choice = input(
            "> "
        ).strip().lower()

        try:
            if choice == "1":
                require_employee(user)

                punch = service.punches.clock_in(
                    user.employee_id
                )

                print(
                    f"CLOCK IN: "
                    f"{punch.timestamp.astimezone().isoformat()}"
                )

            elif choice == "2":
                require_employee(user)

                punch = service.punches.clock_out(
                    user.employee_id
                )

                print(
                    f"CLOCK OUT: "
                    f"{punch.timestamp.astimezone().isoformat()}"
                )

            elif choice == "3":
                require_employee(user)

                print(
                    "CLOCKED IN"
                    if service.punches.status(
                        user.employee_id
                    )
                    else "CLOCKED OUT"
                )

            elif choice == "4":
                require_employee(user)

                punches = service.punches.history(
                    user.employee_id
                )

                for punch in punches:
                    print(
                        f"{punch.id}\t"
                        f"{punch.punch_type.value}\t"
                        f"{punch.timestamp.astimezone().isoformat()}"
                    )

            elif choice == "5" and user.is_manager:
                employee_menu(service)

            elif choice == "6" and user.is_admin:
                account_menu(service)

            elif choice == "l":
                service.auth.logout()
                administrator_login(service)

            elif choice == "q":
                return 0

            else:
                print("Invalid selection.")

        except (
            ValueError,
            TimePunchError,
            AuthorizationError,
            AuthenticationError,
        ) as exc:
            print(
                f"Error: {exc}"
            )


def require_employee(user):
    if user.employee_id is None:
        raise AuthorizationError(
            "This account is not linked to an employee."
        )


def employee_menu(service):
    actor = service.current_user

    while True:
        print()
        print("EMPLOYEE MANAGEMENT")
        print("1. List")
        print("2. Add employee + login")
        print("3. Edit employee")
        print("4. Activate")
        print("5. Deactivate")

        if actor.is_admin:
            print("6. Create login for existing employee")
            print("7. Permanently delete employee")

        print("B. Back")

        choice = input(
            "> "
        ).strip().lower()

        try:
            if choice == "1":
                for employee in service.employees.list(
                    actor,
                    include_inactive=True,
                ):
                    account = (
                        service.employees.account(
                            actor,
                            employee.id,
                        )
                        if service.employees.users
                        .get_by_employee_id(
                            employee.id
                        )
                        else None
                    )

                    print(
                        f"{employee.id}\t"
                        f"{employee.employee_number}\t"
                        f"{employee.name}\t"
                        f"{'LOGIN' if account else 'NO LOGIN'}\t"
                        f"{'ACTIVE' if employee.active else 'INACTIVE'}"
                    )

            elif choice == "2":
                number = input(
                    "Employee number: "
                )

                name = input(
                    "Employee name: "
                )

                pin = getpass.getpass(
                    "4-digit PIN: "
                )

                employee, account = (
                    service.employees.create(
                        actor,
                        number,
                        name,
                        pin,
                        Role.EMPLOYEE,
                    )
                )

                print(
                    f"Created employee "
                    f"{employee.id}: "
                    f"{account.username}"
                )

            elif choice == "3":
                employee_id = int(
                    input("Employee ID: ")
                )

                number = input(
                    "Employee number: "
                )

                name = input(
                    "Employee name: "
                )

                employee = (
                    service.employees.update(
                        actor,
                        employee_id,
                        number,
                        name,
                    )
                )

                print(
                    f"Updated {employee.name}."
                )

            elif choice == "4":
                employee_id = int(
                    input("Employee ID: ")
                )

                employee = (
                    service.employees.set_active(
                        actor,
                        employee_id,
                        True,
                    )
                )

                print(
                    f"{employee.name} activated."
                )

            elif choice == "5":
                employee_id = int(
                    input("Employee ID: ")
                )

                employee = (
                    service.employees.set_active(
                        actor,
                        employee_id,
                        False,
                    )
                )

                print(
                    f"{employee.name} deactivated."
                )

            elif choice == "6" and actor.is_admin:
                employee_id = int(
                    input("Employee ID: ")
                )

                pin = getpass.getpass(
                    "4-digit PIN: "
                )

                account = (
                    service.employees.create_login(
                        actor,
                        employee_id,
                        pin,
                    )
                )

                print(
                    f"Login created: "
                    f"{account.username}"
                )

            elif choice == "7" and actor.is_admin:
                employee_id = int(
                    input("Employee ID: ")
                )

                confirmation = input(
                    "Type DELETE to permanently "
                    "remove employee and history: "
                )

                employee = (
                    service.employees.delete(
                        actor,
                        employee_id,
                        confirmation,
                    )
                )

                print(
                    f"Permanently deleted "
                    f"{employee.name}."
                )

            elif choice == "b":
                return

            else:
                print("Invalid selection.")

        except (
            ValueError,
            TimePunchError,
            AuthorizationError,
        ) as exc:
            print(
                f"Error: {exc}"
            )


def account_menu(service):
    actor = service.current_user

    while True:
        print()
        print("ACCOUNT MANAGEMENT")
        print("1. List")
        print("2. Activate")
        print("3. Deactivate")
        print("4. Change role")
        print("5. Reset password")
        print("B. Back")

        choice = input(
            "> "
        ).strip().lower()

        try:
            if choice == "1":
                for account in (
                    service.auth.list_accounts(
                        actor
                    )
                ):
                    print(
                        f"{account.id}\t"
                        f"{account.username}\t"
                        f"{account.role.value}\t"
                        f"{account.employee_id or '-'}\t"
                        f"{'ACTIVE' if account.active else 'INACTIVE'}"
                    )

            elif choice in {
                "2",
                "3",
            }:
                user_id = int(
                    input("User ID: ")
                )

                active = choice == "2"

                account = (
                    service.auth.set_account_active(
                        actor,
                        user_id,
                        active,
                    )
                )

                print(
                    f"{account.username}: "
                    f"{'ACTIVE' if active else 'INACTIVE'}"
                )

            elif choice == "4":
                user_id = int(
                    input("User ID: ")
                )

                print(
                    "1. Employee"
                )
                print(
                    "2. Manager"
                )
                print(
                    "3. Administrator"
                )

                role_choice = input(
                    "> "
                )

                role = {
                    "1": Role.EMPLOYEE,
                    "2": Role.MANAGER,
                    "3": Role.ADMINISTRATOR,
                }[role_choice]

                account = (
                    service.auth.change_role(
                        actor,
                        user_id,
                        role,
                    )
                )

                print(
                    f"{account.username}: "
                    f"{account.role.value}"
                )

            elif choice == "5":
                user_id = int(
                    input("User ID: ")
                )

                password = getpass.getpass(
                    "New password: "
                )

                service.auth.reset_password(
                    actor,
                    user_id,
                    password,
                )

                print(
                    "Password reset."
                )

            elif choice == "b":
                return

            else:
                print("Invalid selection.")

        except (
            ValueError,
            TimePunchError,
            AuthorizationError,
        ) as exc:
            print(
                f"Error: {exc}"
            )


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.gui:
        from ..gui.app import main as gui_main
        return gui_main()

    if args.tui:
        from ..tui.app import main as tui_main
        tui_main()
        return 0

    service = TimePunchService()

    try:
        if args.setup:
            setup(service)
            return 0

        if args.cli:
            return interactive_cli(service)

        if args.command is None:
            from ..tui.app import main as tui_main
            tui_main()
            return 0

        if args.command == "employee":
            administrator_login(service)

            if args.employee_command == "add":
                pin = getpass.getpass(
                    "4-digit PIN: "
                )

                employee, account = (
                    service.employees.create(
                        service.current_user,
                        args.employee_number,
                        args.name,
                        pin,
                        Role(args.role),
                    )
                )

                print(
                    f"Created employee "
                    f"{employee.id}: "
                    f"{account.username}"
                )

            elif args.employee_command == "list":
                for employee in (
                    service.employees.list(
                        service.current_user,
                        include_inactive=True,
                    )
                ):
                    print(
                        f"{employee.id}\t"
                        f"{employee.employee_number}\t"
                        f"{employee.name}\t"
                        f"{'ACTIVE' if employee.active else 'INACTIVE'}"
                    )

            elif args.employee_command == "edit":
                employee = (
                    service.employees.update(
                        service.current_user,
                        args.employee_id,
                        args.employee_number,
                        args.name,
                    )
                )

                print(
                    f"Updated {employee.name}."
                )

            elif args.employee_command in {
                "activate",
                "deactivate",
            }:
                active = (
                    args.employee_command
                    == "activate"
                )

                employee = (
                    service.employees.set_active(
                        service.current_user,
                        args.employee_id,
                        active,
                    )
                )

                print(
                    f"{employee.name}: "
                    f"{'ACTIVE' if active else 'INACTIVE'}"
                )

            elif args.employee_command == "login":
                pin = getpass.getpass(
                    "4-digit PIN: "
                )

                account = (
                    service.employees.create_login(
                        service.current_user,
                        args.employee_id,
                        pin,
                    )
                )

                print(
                    f"Login created: "
                    f"{account.username}"
                )

            elif args.employee_command == "delete":
                confirmation = input(
                    "Type DELETE to permanently "
                    "remove employee and history: "
                )

                employee = (
                    service.employees.delete(
                        service.current_user,
                        args.employee_id,
                        confirmation,
                    )
                )

                print(
                    f"Permanently deleted "
                    f"{employee.name}."
                )

            return 0

        if args.command == "account":
            administrator_login(service)

            if args.account_command == "list":
                for account in (
                    service.auth.list_accounts(
                        service.current_user
                    )
                ):
                    print(
                        f"{account.id}\t"
                        f"{account.username}\t"
                        f"{account.role.value}\t"
                        f"{account.employee_id or '-'}\t"
                        f"{'ACTIVE' if account.active else 'INACTIVE'}"
                    )

            elif args.account_command in {
                "activate",
                "deactivate",
            }:
                active = (
                    args.account_command
                    == "activate"
                )

                account = (
                    service.auth.set_account_active(
                        service.current_user,
                        args.user_id,
                        active,
                    )
                )

                print(
                    f"{account.username}: "
                    f"{'ACTIVE' if active else 'INACTIVE'}"
                )

            return 0

        administrator_login(service)

        employee_id = args.employee_id

        if employee_id is None:
            employee_id = (
                service.current_user.employee_id
            )

        if employee_id is None:
            raise AuthorizationError(
                "An employee ID is required."
            )

        if args.command == "clock-in":
            punch = service.punches.clock_in(
                employee_id
            )

            print(
                punch.timestamp.astimezone().isoformat()
            )

        elif args.command == "clock-out":
            punch = service.punches.clock_out(
                employee_id
            )

            print(
                punch.timestamp.astimezone().isoformat()
            )

        elif args.command == "status":
            print(
                "CLOCKED IN"
                if service.punches.status(
                    employee_id
                )
                else "CLOCKED OUT"
            )

        elif args.command == "history":
            for punch in service.punches.history(
                employee_id,
                limit=args.limit,
            ):
                print(
                    f"{punch.id}\t"
                    f"{punch.punch_type.value}\t"
                    f"{punch.timestamp.astimezone().isoformat()}"
                )

        return 0

    except (
        ValueError,
        TimePunchError,
        AuthorizationError,
        AuthenticationError,
    ) as exc:
        print(
            f"Error: {exc}"
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
