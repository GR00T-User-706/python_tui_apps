from __future__ import annotations
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Input, Label, Static
from ...core.authorization import AuthorizationError
from ...core.exceptions import TimePunchError
from ...services import TimePunchService

class TimePunchTUI(App):
    TITLE = "Time Punch"
    BINDINGS = [("q", "quit", "Quit"), ("r", "refresh", "Refresh"), ("l", "logout", "Logout")]

    def __init__(self, service=None):
        super().__init__()
        self.service = service or TimePunchService()

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="main"):
            yield Static("Loading...", id="content")
        yield Footer()

    def on_mount(self):
        self.show_start()

    def replace_main(self, *widgets):
        main = self.query_one("#main", Vertical)
        main.remove_children()
        main.mount(*widgets)

    def show_start(self):
        self.show_setup() if self.service.setup_required else self.show_login()

    def show_setup(self):
        self.replace_main(
            Label("FIRST-RUN SETUP"),
            Static("Create the first administrator account."),
            Label("Username"), Input(id="setup-user"),
            Label("Password"), Input(id="setup-pass", password=True),
            Label("Confirm password"), Input(id="setup-confirm", password=True),
            Button("Create Administrator", id="setup"),
            Static("", id="message"),
        )

    def show_login(self):
        self.replace_main(
            Label("TIME PUNCH LOGIN"),
            Label("Username"), Input(id="user"),
            Label("Password"), Input(id="pass", password=True),
            Horizontal(Button("Login", id="login"), Button("Quit", id="quit")),
            Static("", id="message"),
        )

    def show_home(self):
        user = self.service.current_user
        self.replace_main(
            Label(f"Logged in: {user.username} ({user.role.value})"),
            Static(f"Employee ID: {user.employee_id or 'not linked'}"),
            Horizontal(
                Button("Clock In", id="clock-in", disabled=user.employee_id is None),
                Button("Clock Out", id="clock-out", disabled=user.employee_id is None),
            ),
            Horizontal(
                Button("Status", id="status", disabled=user.employee_id is None),
                Button("History", id="history", disabled=user.employee_id is None),
            ),
            Button("Employee Management", id="employees", disabled=not user.is_manager),
            Button("Logout", id="logout"),
            Static("", id="message"),
        )
        self.refresh_status()

    def refresh_status(self):
        user = self.service.current_user
        if not user or user.employee_id is None:
            return
        try:
            punch = self.service.punches.status(user.employee_id)
            text = f"CLOCKED IN since {punch.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}" if punch else "CLOCKED OUT"
        except Exception as exc:
            text = f"Status: {exc}"
        self.query_one("#message", Static).update(text)

    def show_employees(self):
        try:
            employees = self.service.employees.list(self.service.current_user)
        except AuthorizationError as exc:
            self.query_one("#message", Static).update(str(exc))
            return
        lines = ["EMPLOYEES", ""]
        for e in employees:
            lines.append(f"{e.id:>4}  {e.name:<30} {e.employee_number or '-':<12} {'ACTIVE' if e.active else 'INACTIVE'}")
        self.replace_main(
            Static("\n".join(lines) if employees else "No employees exist."),
            Label("Add employee"), Input(id="emp-name", placeholder="Full name"),
            Input(id="emp-number", placeholder="Employee number (optional)"),
            Button("Add Employee", id="emp-add"),
            Label("Change status"), Input(id="emp-id", placeholder="Employee ID"),
            Horizontal(Button("Activate", id="activate"), Button("Deactivate", id="deactivate")),
            Button("Back", id="back"), Static("", id="message"),
        )

    def on_button_pressed(self, event):
        bid = event.button.id
        try:
            if bid == "quit": self.exit()
            elif bid == "setup":
                p = self.query_one("#setup-pass", Input).value
                if p != self.query_one("#setup-confirm", Input).value: raise ValueError("Passwords do not match.")
                self.service.auth.bootstrap_admin(self.query_one("#setup-user", Input).value, p)
                self.show_home()
            elif bid == "login":
                self.service.auth.login(self.query_one("#user", Input).value, self.query_one("#pass", Input).value)
                self.show_home()
            elif bid == "logout":
                self.service.auth.logout(); self.show_login()
            elif bid == "employees": self.show_employees()
            elif bid == "back": self.show_home()
            elif bid == "status": self.refresh_status()
            elif bid == "clock-in":
                p = self.service.punches.clock_in(self.service.current_user.employee_id)
                self.query_one("#message", Static).update(f"CLOCK IN: {p.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}")
            elif bid == "clock-out":
                p = self.service.punches.clock_out(self.service.current_user.employee_id)
                self.query_one("#message", Static).update(f"CLOCK OUT: {p.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}")
            elif bid == "history":
                punches = self.service.punches.history(self.service.current_user.employee_id)
                self.replace_main(Static("\n".join(f"{p.id}  {p.punch_type.value}  {p.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}" for p in punches) or "No punches."), Button("Back", id="back"))
            elif bid == "emp-add":
                e = self.service.employees.create(self.service.current_user, self.query_one("#emp-name", Input).value, self.query_one("#emp-number", Input).value.strip() or None)
                self.show_employees()
            elif bid in ("activate", "deactivate"):
                eid = int(self.query_one("#emp-id", Input).value)
                self.service.employees.set_active(self.service.current_user, eid, bid == "activate")
                self.show_employees()
        except (ValueError, TimePunchError, AuthorizationError) as exc:
            self.query_one("#message", Static).update(f"Error: {exc}")

    def action_refresh(self):
        self.show_home() if self.service.current_user else self.show_start()

    def action_logout(self):
        self.service.auth.logout()
        self.show_login()

def main():
    TimePunchTUI().run()

if __name__ == "__main__":
    main()
