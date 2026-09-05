from __future__ import annotations

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Input, Label, Static

from ...core.authorization import AuthorizationError
from ...core.exceptions import TimePunchError
from ...services import TimePunchService


class TimePunchTUI(App):
    TITLE = "Time Punch"

    CSS = """
    Screen { align: center middle; }
    #main { width: 82; height: auto; padding: 2; }
    Input { margin-bottom: 1; }
    Button { margin: 1; }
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
            self.query_one("#message", Static).update(text)
        except Exception:
            pass

    async def show_start(self) -> None:
        if self.service.setup_required:
            await self.show_setup()
        else:
            await self.show_login()

    async def show_setup(self) -> None:
        await self.replace_main(
            Label("FIRST-RUN SETUP"),
            Static("Create the first administrator account."),
            Label("Username"),
            Input(id="setup-user"),
            Label("Password"),
            Input(id="setup-pass", password=True),
            Label("Confirm password"),
            Input(id="setup-confirm", password=True),
            Button("Create Administrator", id="setup"),
            Static("", id="message"),
        )

    async def show_login(self) -> None:
        await self.replace_main(
            Label("TIME PUNCH LOGIN"),
            Label("Username"),
            Input(id="user"),
            Label("Password"),
            Input(id="pass", password=True),
            Horizontal(
                Button("Login", id="login"),
                Button("Quit", id="quit"),
            ),
            Static("", id="message"),
        )

    async def show_home(self) -> None:
        user = self.service.current_user

        if user is None:
            await self.show_login()
            return

        await self.replace_main(
            Label(f"Logged in: {user.username} ({user.role.value})"),
            Static(f"Employee ID: {user.employee_id or 'not linked'}"),
            Horizontal(
                Button(
                    "Clock In",
                    id="clock-in",
                    disabled=user.employee_id is None,
                ),
                Button(
                    "Clock Out",
                    id="clock-out",
                    disabled=user.employee_id is None,
                ),
            ),
            Horizontal(
                Button(
                    "Status",
                    id="status",
                    disabled=user.employee_id is None,
                ),
                Button(
                    "History",
                    id="history",
                    disabled=user.employee_id is None,
                ),
            ),
            Button(
                "Employee Management",
                id="employees",
                disabled=not user.is_manager,
            ),
            Button("Logout", id="logout"),
            Static("", id="message"),
        )

        self.refresh_status()

    def refresh_status(self) -> None:
        user = self.service.current_user

        if user is None or user.employee_id is None:
            return

        try:
            punch = self.service.punches.status(user.employee_id)

            if punch:
                self.message(
                    "CLOCKED IN since "
                    f"{punch.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}"
                )
            else:
                self.message("CLOCKED OUT")

        except TimePunchError as exc:
            self.message(f"Error: {exc}")

    async def show_employees(self) -> None:
        employees = self.service.employees.list(
            self.service.current_user,
            include_inactive=True,
        )

        lines = ["EMPLOYEES", ""]

        if not employees:
            lines.append("No employees exist.")
        else:
            for employee in employees:
                state = "ACTIVE" if employee.active else "INACTIVE"
                lines.append(
                    f"{employee.id:>4}  "
                    f"{employee.employee_number:<16}"
                    f" {employee.name:<30} {state}"
                )

        await self.replace_main(
            Static("\n".join(lines)),
            Label("Add employee"),
            Input(
                id="emp-number",
                placeholder="Employee number",
            ),
            Input(
                id="emp-name",
                placeholder="Full name",
            ),
            Button(
                "Add Employee",
                id="emp-add",
            ),
            Label("Change employee status"),
            Input(
                id="emp-id",
                placeholder="Employee ID",
            ),
            Horizontal(
                Button("Activate", id="activate"),
                Button("Deactivate", id="deactivate"),
            ),
            Button("Back", id="back"),
            Static("", id="message"),
        )

    async def on_button_pressed(self, event) -> None:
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

            elif bid == "login":
                self.service.auth.login(
                    self.query_one("#user", Input).value,
                    self.query_one("#pass", Input).value,
                )

                await self.show_home()

            elif bid == "logout":
                self.service.auth.logout()
                await self.show_login()

            elif bid == "employees":
                await self.show_employees()

            elif bid == "back":
                await self.show_home()

            elif bid == "status":
                self.refresh_status()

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

            elif bid == "history":
                punches = self.service.punches.history(
                    self.service.current_user.employee_id
                )

                lines = [
                    f"{p.id}  "
                    f"{p.punch_type.value}  "
                    f"{p.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}"
                    for p in punches
                ]

                await self.replace_main(
                    Static(
                        "\n".join(lines)
                        if lines
                        else "No punches."
                    ),
                    Button("Back", id="back"),
                )

            elif bid == "emp-add":
                employee = self.service.employees.create(
                    self.service.current_user,
                    self.query_one(
                        "#emp-number",
                        Input,
                    ).value,
                    self.query_one(
                        "#emp-name",
                        Input,
                    ).value,
                )

                await self.show_employees()

                self.message(
                    f"Created employee "
                    f"{employee.id}: {employee.name}"
                )

            elif bid in {"activate", "deactivate"}:
                employee_id = int(
                    self.query_one(
                        "#emp-id",
                        Input,
                    ).value
                )

                employee = self.service.employees.set_active(
                    self.service.current_user,
                    employee_id,
                    bid == "activate",
                )

                await self.show_employees()

                self.message(
                    f"Updated {employee.name}."
                )

        except (
            ValueError,
            TimePunchError,
            AuthorizationError,
        ) as exc:
            self.message(f"Error: {exc}")

    async def action_refresh(self) -> None:
        if self.service.current_user:
            await self.show_home()
        else:
            await self.show_start()

    async def action_logout(self) -> None:
        self.service.auth.logout()
        await self.show_login()


def main():
    TimePunchTUI().run()


if __name__ == "__main__":
    main()
