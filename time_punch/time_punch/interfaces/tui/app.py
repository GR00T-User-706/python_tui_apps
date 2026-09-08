from __future__ import annotations

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import (
    Button,
    Footer,
    Header,
    Input,
    Label,
    Select,
    Static,
)

from ...core.authorization import AuthorizationError, Role
from ...core.exceptions import TimePunchError
from ...services import TimePunchService


class TimePunchTUI(App):
    TITLE = "Time Punch"

    CSS = """
    Screen {
        align: center middle;
    }

    #main {
        width: 94;
        height: auto;
        padding: 2;
    }

    Input,
    Select {
        margin-bottom: 1;
    }

    Button {
        margin: 1;
    }

    .danger {
        color: red;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("r", "refresh", "Refresh"),
        ("l", "logout", "Logout"),
    ]

    def __init__(self, service=None):
        super().__init__()
        self.service = service or TimePunchService()

    def compose(self) -> ComposeResult:
        yield Header()

        with Vertical(id="main"):
            yield Static("Loading...", id="content")

        yield Footer()

    async def on_mount(self) -> None:
        await self.show_start()

    async def replace_main(self, *widgets) -> None:
        main = self.query_one("#main", Vertical)

        await main.remove_children()
        await main.mount(*widgets)

    def message(self, text: str) -> None:
        try:
            self.query_one(
                "#message",
                Static,
            ).update(text)
        except Exception:
            pass

    def employee_options(self):
        employees = self.service.employees.employees.list(
            include_inactive=False
        )

        options = []

        for employee in employees:
            account = (
                self.service.employees.users
                .get_by_employee_id(employee.id)
            )

            if account is not None and account.active:
                options.append(
                    (
                        employee.name,
                        employee.id,
                    )
                )

        return options

    def employee_management_options(
        self,
        include_no_login=True,
    ):
        employees = self.service.employees.list(
            self.service.current_user,
            include_inactive=True,
        )

        options = []

        for employee in employees:
            account = self.service.employees.users.get_by_employee_id(
                employee.id
            )

            if include_no_login and account is None:
                label = (
                    f"{employee.name} "
                    f"[NO LOGIN]"
                )
            else:
                label = employee.name

            options.append(
                (label, employee.id)
            )

        return options

    async def show_start(self):
        if self.service.setup_required:
            await self.show_setup()
        else:
            await self.show_login()

    async def show_setup(self):
        await self.replace_main(
            Label("FIRST-RUN SETUP"),
            Static(
                "Create the first administrator account."
            ),
            Label("Administrator username"),
            Input(id="setup-user"),
            Label("Administrator password"),
            Input(
                id="setup-pass",
                password=True,
            ),
            Label("Confirm password"),
            Input(
                id="setup-confirm",
                password=True,
            ),
            Button(
                "Create Administrator",
                id="setup",
            ),
            Static("", id="message"),
        )

    async def show_login(self):
        employee_options = self.employee_options()

        await self.replace_main(
            Label("TIME PUNCH"),
            Label("Employee Login"),
            Select(
                employee_options,
                prompt="Select your name",
                id="employee-login",
                allow_blank=True,
            ),
            Input(
                id="employee-pin",
                placeholder="4-digit PIN",
                password=True,
                max_length=4,
            ),
            Button(
                "Employee Login",
                id="employee-login-button",
            ),
            Label("Administrator / Manager Login"),
            Input(
                id="admin-user",
                placeholder="Username",
            ),
            Input(
                id="admin-pass",
                placeholder="Password",
                password=True,
            ),
            Button(
                "Administrator Login",
                id="admin-login",
            ),
            Button(
                "Quit",
                id="quit",
            ),
            Static("", id="message"),
        )

    async def show_home(self):
        user = self.service.current_user

        if user is None:
            await self.show_login()
            return

        controls = [
            Label(
                f"Logged in: {user.username} "
                f"({user.role.value})"
            ),
            Static(
                "Employee ID: "
                f"{user.employee_id or 'not linked'}"
            ),
        ]

        if user.employee_id is not None:
            controls.extend(
                [
                    Horizontal(
                        Button(
                            "Clock In",
                            id="clock-in",
                        ),
                        Button(
                            "Clock Out",
                            id="clock-out",
                        ),
                    ),
                    Horizontal(
                        Button(
                            "Status",
                            id="status",
                        ),
                        Button(
                            "History",
                            id="history",
                        ),
                    ),
                ]
            )

        if user.is_manager:
            controls.append(
                Button(
                    "Employee Management",
                    id="employees",
                )
            )

        if user.is_admin:
            controls.append(
                Button(
                    "User Account Management",
                    id="accounts",
                )
            )

        controls.extend(
            [
                Button(
                    "Logout",
                    id="logout",
                ),
                Static("", id="message"),
            ]
        )

        await self.replace_main(*controls)

        self.refresh_status()

    def refresh_status(self):
        user = self.service.current_user

        if (
            user is None
            or user.employee_id is None
        ):
            return

        try:
            punch = self.service.punches.status(
                user.employee_id
            )

            if punch:
                self.message(
                    "CLOCKED IN since "
                    f"{punch.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}"
                )
            else:
                self.message("CLOCKED OUT")

        except TimePunchError as exc:
            self.message(f"Error: {exc}")

    async def show_employees(self):
        actor = self.service.current_user

        employees = self.service.employees.list(
            actor,
            include_inactive=True,
        )

        lines = [
            "EMPLOYEES",
            "",
            "ID   NUMBER           NAME                           LOGIN       STATUS",
            "-" * 85,
        ]

        for employee in employees:
            account = (
                self.service.employees.users
                .get_by_employee_id(employee.id)
            )

            login = (
                "YES"
                if account is not None
                else "NO"
            )

            status = (
                "ACTIVE"
                if employee.active
                else "INACTIVE"
            )

            lines.append(
                f"{employee.id:>3}  "
                f"{employee.employee_number:<16}"
                f"{employee.name:<31}"
                f"{login:<12}"
                f"{status}"
            )

        widgets = [
            Static("\n".join(lines)),
            Label("Create Employee + Login"),
            Input(
                id="new-number",
                placeholder="Employee number",
            ),
            Input(
                id="new-name",
                placeholder="Employee name",
            ),
            Input(
                id="new-pin",
                placeholder="4-digit employee PIN",
                password=True,
                max_length=4,
            ),
            Select(
                [
                    ("Employee", Role.EMPLOYEE),
                    ("Manager", Role.MANAGER),
                ],
                prompt="Select role",
                value=Role.EMPLOYEE,
                id="new-role",
            ),
            Button(
                "Create Employee + Login",
                id="emp-create",
            ),
            Label("Create Login for Existing Employee"),
            Select(
                self.employee_management_options(
                    include_no_login=True
                ),
                prompt="Select employee",
                id="existing-employee",
                allow_blank=True,
            ),
            Input(
                id="existing-pin",
                placeholder="4-digit PIN",
                password=True,
                max_length=4,
            ),
            Button(
                "Create Login",
                id="create-login",
            ),
            Label("Edit Existing Employee"),
            Select(
                self.employee_management_options(
                    include_no_login=True
                ),
                prompt="Select employee",
                id="edit-employee",
                allow_blank=True,
            ),
            Input(
                id="edit-number",
                placeholder="New employee number",
            ),
            Input(
                id="edit-name",
                placeholder="New employee name",
            ),
            Button(
                "Save Employee Changes",
                id="employee-edit",
            ),
            Label("Employee Status"),
            Select(
                self.employee_management_options(
                    include_no_login=True
                ),
                prompt="Select employee",
                id="status-employee",
                allow_blank=True,
            ),
            Horizontal(
                Button(
                    "Activate",
                    id="activate",
                ),
                Button(
                    "Deactivate",
                    id="deactivate",
                ),
            ),
        ]

        if actor.is_admin:
            widgets.extend(
                [
                    Label(
                        "PERMANENT DELETE"
                    ),
                    Static(
                        "This permanently deletes "
                        "the employee, login, and "
                        "all punch history."
                    ),
                    Select(
                        self.employee_management_options(
                            include_no_login=True
                        ),
                        prompt="Select employee",
                        id="delete-employee",
                        allow_blank=True,
                    ),
                    Input(
                        id="delete-confirm",
                        placeholder="Type DELETE",
                    ),
                    Button(
                        "PERMANENTLY DELETE EMPLOYEE",
                        id="employee-delete",
                        classes="danger",
                    ),
                ]
            )

        widgets.extend(
            [
                Button(
                    "Back",
                    id="back",
                ),
                Static("", id="message"),
            ]
        )

        await self.replace_main(*widgets)

    async def show_accounts(self):
        accounts = self.service.auth.list_accounts(
            self.service.current_user
        )

        lines = [
            "USER ACCOUNTS",
            "",
            "ID   USERNAME                       ROLE            EMPLOYEE   STATUS",
            "-" * 80,
        ]

        for account in accounts:
            employee = (
                str(account.employee_id)
                if account.employee_id is not None
                else "-"
            )

            status = (
                "ACTIVE"
                if account.active
                else "INACTIVE"
            )

            lines.append(
                f"{account.id:>3}  "
                f"{account.username:<31}"
                f"{account.role.value:<16}"
                f"{employee:<11}"
                f"{status}"
            )

        await self.replace_main(
            Static("\n".join(lines)),
            Label("Select Account"),
            Select(
                [
                    (
                        account.username,
                        account.id,
                    )
                    for account in accounts
                ],
                prompt="Select account",
                id="account-select",
                allow_blank=True,
            ),
            Select(
                [
                    ("Employee", Role.EMPLOYEE),
                    ("Manager", Role.MANAGER),
                    ("Administrator", Role.ADMINISTRATOR),
                ],
                prompt="Select new role",
                id="account-role",
                allow_blank=True,
            ),
            Button(
                "Change Role",
                id="account-role-save",
            ),
            Horizontal(
                Button(
                    "Activate Account",
                    id="account-activate",
                ),
                Button(
                    "Deactivate Account",
                    id="account-deactivate",
                ),
            ),
            Input(
                id="account-password",
                placeholder="New password (8+ characters)",
                password=True,
            ),
            Button(
                "Reset Password",
                id="account-reset-password",
            ),
            Button(
                "Back",
                id="back",
            ),
            Static("", id="message"),
        )

    async def show_history(self):
        user = self.service.current_user

        punches = self.service.punches.history(
            user.employee_id
        )

        lines = [
            "PUNCH HISTORY",
            "",
        ]

        if not punches:
            lines.append("No punches.")

        else:
            for punch in punches:
                lines.append(
                    f"{punch.id}  "
                    f"{punch.punch_type.value:<10} "
                    f"{punch.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}"
                )

        await self.replace_main(
            Static("\n".join(lines)),
            Button(
                "Back",
                id="back",
            ),
        )

    async def on_button_pressed(self, event):
        bid = event.button.id

        try:
            if bid == "quit":
                self.exit()

            elif bid == "setup":
                password = self.query_one(
                    "#setup-pass",
                    Input,
                ).value

                confirmation = self.query_one(
                    "#setup-confirm",
                    Input,
                ).value

                if password != confirmation:
                    raise ValueError(
                        "Passwords do not match."
                    )

                self.service.auth.bootstrap_admin(
                    self.query_one(
                        "#setup-user",
                        Input,
                    ).value,
                    password,
                )

                await self.show_home()

            elif bid == "employee-login-button":
                employee_id = self.query_one(
                    "#employee-login",
                    Select,
                ).value

                if employee_id is Select.BLANK:
                    raise ValueError(
                        "Select your name."
                    )

                pin = self.query_one(
                    "#employee-pin",
                    Input,
                ).value

                self.service.auth.login_employee(
                    employee_id,
                    pin,
                )

                await self.show_home()

            elif bid == "admin-login":
                self.service.auth.login(
                    self.query_one(
                        "#admin-user",
                        Input,
                    ).value,
                    self.query_one(
                        "#admin-pass",
                        Input,
                    ).value,
                )

                await self.show_home()

            elif bid == "logout":
                self.service.auth.logout()
                await self.show_login()

            elif bid == "employees":
                await self.show_employees()

            elif bid == "accounts":
                await self.show_accounts()

            elif bid == "back":
                await self.show_home()

            elif bid == "clock-in":
                punch = self.service.punches.clock_in(
                    self.service.current_user.employee_id
                )

                self.message(
                    "CLOCK IN: "
                    f"{punch.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}"
                )

            elif bid == "clock-out":
                punch = self.service.punches.clock_out(
                    self.service.current_user.employee_id
                )

                self.message(
                    "CLOCK OUT: "
                    f"{punch.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}"
                )

            elif bid == "status":
                self.refresh_status()

            elif bid == "history":
                await self.show_history()

            elif bid == "emp-create":
                pin = self.query_one(
                    "#new-pin",
                    Input,
                ).value

                role = self.query_one(
                    "#new-role",
                    Select,
                ).value

                if role is Select.BLANK:
                    role = Role.EMPLOYEE

                employee, account = (
                    self.service.employees.create(
                        self.service.current_user,
                        self.query_one(
                            "#new-number",
                            Input,
                        ).value,
                        self.query_one(
                            "#new-name",
                            Input,
                        ).value,
                        pin,
                        role,
                    )
                )

                await self.show_employees()

                self.message(
                    f"Created {employee.name} "
                    f"with login."
                )

            elif bid == "create-login":
                employee_id = self.query_one(
                    "#existing-employee",
                    Select,
                ).value

                if employee_id is Select.BLANK:
                    raise ValueError(
                        "Select an employee."
                    )

                pin = self.query_one(
                    "#existing-pin",
                    Input,
                ).value

                account = (
                    self.service.employees.create_login(
                        self.service.current_user,
                        employee_id,
                        pin,
                    )
                )

                await self.show_employees()

                self.message(
                    f"Login created for "
                    f"{account.username}."
                )

            elif bid == "employee-edit":
                employee_id = self.query_one(
                    "#edit-employee",
                    Select,
                ).value

                if employee_id is Select.BLANK:
                    raise ValueError(
                        "Select an employee."
                    )

                employee = (
                    self.service.employees.update(
                        self.service.current_user,
                        employee_id,
                        self.query_one(
                            "#edit-number",
                            Input,
                        ).value,
                        self.query_one(
                            "#edit-name",
                            Input,
                        ).value,
                    )
                )

                await self.show_employees()

                self.message(
                    f"Updated {employee.name}."
                )

            elif bid in {
                "activate",
                "deactivate",
            }:
                employee_id = self.query_one(
                    "#status-employee",
                    Select,
                ).value

                if employee_id is Select.BLANK:
                    raise ValueError(
                        "Select an employee."
                    )

                active = bid == "activate"

                employee = (
                    self.service.employees.set_active(
                        self.service.current_user,
                        employee_id,
                        active,
                    )
                )

                await self.show_employees()

                self.message(
                    f"{employee.name}: "
                    f"{'ACTIVE' if active else 'INACTIVE'}"
                )

            elif bid == "employee-delete":
                employee_id = self.query_one(
                    "#delete-employee",
                    Select,
                ).value

                if employee_id is Select.BLANK:
                    raise ValueError(
                        "Select an employee."
                    )

                confirmation = self.query_one(
                    "#delete-confirm",
                    Input,
                ).value.strip()

                employee = (
                    self.service.employees.delete(
                        self.service.current_user,
                        employee_id,
                        confirmation,
                    )
                )

                await self.show_employees()

                self.message(
                    f"Permanently deleted "
                    f"{employee.name}."
                )

            elif bid in {
                "account-activate",
                "account-deactivate",
            }:
                user_id = self.query_one(
                    "#account-select",
                    Select,
                ).value

                if user_id is Select.BLANK:
                    raise ValueError(
                        "Select an account."
                    )

                active = bid == "account-activate"

                account = (
                    self.service.auth.set_account_active(
                        self.service.current_user,
                        user_id,
                        active,
                    )
                )

                await self.show_accounts()

                self.message(
                    f"{account.username}: "
                    f"{'ACTIVE' if active else 'INACTIVE'}"
                )

            elif bid == "account-role-save":
                user_id = self.query_one(
                    "#account-select",
                    Select,
                ).value

                role = self.query_one(
                    "#account-role",
                    Select,
                ).value

                if user_id is Select.BLANK:
                    raise ValueError(
                        "Select an account."
                    )

                if role is Select.BLANK:
                    raise ValueError(
                        "Select a role."
                    )

                account = (
                    self.service.auth.change_role(
                        self.service.current_user,
                        user_id,
                        role,
                    )
                )

                await self.show_accounts()

                self.message(
                    f"{account.username}: "
                    f"role changed to "
                    f"{account.role.value}."
                )

            elif bid == "account-reset-password":
                user_id = self.query_one(
                    "#account-select",
                    Select,
                ).value

                password = self.query_one(
                    "#account-password",
                    Input,
                ).value

                if user_id is Select.BLANK:
                    raise ValueError(
                        "Select an account."
                    )

                self.service.auth.reset_password(
                    self.service.current_user,
                    user_id,
                    password,
                )

                self.message(
                    "Password reset."
                )

        except (
            ValueError,
            TimePunchError,
            AuthorizationError,
        ) as exc:
            self.message(
                f"Error: {exc}"
            )

    async def action_refresh(self):
        if self.service.current_user:
            await self.show_home()
        else:
            await self.show_start()

    async def action_logout(self):
        self.service.auth.logout()
        await self.show_login()


def main():
    TimePunchTUI().run()


if __name__ == "__main__":
    main()
