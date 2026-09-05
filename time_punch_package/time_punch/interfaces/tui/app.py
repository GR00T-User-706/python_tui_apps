from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Input, Label, Static

from ...core.exceptions import TimePunchError
from ...services import TimePunchService

class TimePunchTUI(App):
    TITLE = "Time Punch"
    CSS = """
    Screen { align: center middle; }
    #main { width: 70; height: auto; padding: 2; }
    Button { margin: 1; }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("r", "refresh", "Refresh"),
    ]

    def __init__(self, service=None):
        super().__init__()
        self.service = service or TimePunchService()

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="main"):
            yield Label("Employee ID")
            yield Input(placeholder="Enter employee ID", id="employee")
            with Horizontal():
                yield Button("Clock In", id="in")
                yield Button("Clock Out", id="out")
            yield Static("Status: unknown", id="status")
            yield Static("", id="message")
        yield Footer()

    def _employee_id(self):
        value = self.query_one("#employee", Input).value.strip()
        if not value.isdigit():
            raise ValueError("Employee ID must be numeric.")
        return int(value)

    def _refresh_status(self):
        try:
            punch = self.service.punches.status(self._employee_id())
            if punch:
                text = f"Status: CLOCKED IN since {punch.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}"
            else:
                text = "Status: CLOCKED OUT"
        except (ValueError, TimePunchError) as exc:
            text = f"Status: {exc}"
        self.query_one("#status", Static).update(text)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        try:
            employee_id = self._employee_id()
            if event.button.id == "in":
                punch = self.service.punches.clock_in(employee_id)
            else:
                punch = self.service.punches.clock_out(employee_id)
            self.query_one("#message", Static).update(
                f"{punch.punch_type.value}: "
                f"{punch.timestamp.astimezone():%Y-%m-%d %H:%M:%S %Z}"
            )
            self._refresh_status()
        except (ValueError, TimePunchError) as exc:
            self.query_one("#message", Static).update(f"Error: {exc}")

    def action_refresh(self):
        self._refresh_status()
