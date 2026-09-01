#!/usr/bin/env python3
"""
Work Pay Tracker
A Textual TUI for tracking work hours, real-time shifts, lunch deductions,
hourly pay, income totals, and biweekly pay periods.
"""

from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal
from textual.screen import ModalScreen
from textual.widgets import Button, DataTable, Footer, Header, Input, Label, Static, TabbedContent, TabPane


# Application paths

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
BACKUP_DIR = DATA_DIR / "backups"
DB_PATH = DATA_DIR / "work_pay_tracker.db"

DATA_DIR.mkdir(parents=True, exist_ok=True)
BACKUP_DIR.mkdir(parents=True, exist_ok=True)


# Helper functions

def format_minutes(minutes: int) -> str:
    minutes = max(0, int(minutes))
    hours, mins = divmod(minutes, 60)
    return f"{hours}h {mins:02d}m"


def format_money(amount: float) -> str:
    return f"${float(amount):,.2f}"


def parse_time(value: str) -> datetime:
    value = value.strip()
    for time_format in ("%H:%M", "%H:%M:%S"):
        try:
            return datetime.strptime(value, time_format)
        except ValueError:
            continue
    raise ValueError("Time must be HH:MM, for example 07:00")


def calculate_shift(clock_in: str, clock_out: str, lunch_minutes: int, hourly_rate: float) -> tuple[int, int, float]:
    start = parse_time(clock_in)
    end = parse_time(clock_out)

    if end <= start:
        end += timedelta(days=1)

    total_minutes = int((end - start).total_seconds() // 60)
    paid_minutes = max(0, total_minutes - lunch_minutes)
    gross_income = round((paid_minutes / 60) * hourly_rate, 2)
    return total_minutes, paid_minutes, gross_income


# Database

class Database:
    DEFAULT_HOURLY_RATE = 20.00
    DEFAULT_LUNCH_MINUTES = 30
    PAY_PERIOD_DAYS = 14

    def __init__(self, path: Path):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.initialize()

    def initialize(self) -> None:
        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS work_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                work_date TEXT NOT NULL,
                clock_in TEXT NOT NULL,
                clock_out TEXT NOT NULL,
                total_minutes INTEGER NOT NULL,
                lunch_minutes INTEGER NOT NULL,
                paid_minutes INTEGER NOT NULL,
                hourly_rate REAL NOT NULL,
                gross_income REAL NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS active_shift (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                clock_in TEXT NOT NULL,
                hourly_rate REAL NOT NULL,
                lunch_minutes INTEGER NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pay_periods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                expected_income REAL NOT NULL DEFAULT 0,
                actual_income REAL,
                status TEXT NOT NULL DEFAULT 'pending',
                paid_date TEXT,
                UNIQUE(start_date, end_date)
            )
        """)

        defaults = {
            "hourly_rate": str(self.DEFAULT_HOURLY_RATE),
            "lunch_minutes": str(self.DEFAULT_LUNCH_MINUTES),
        }

        for key, value in defaults.items():
            cursor.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                (key, value),
            )

        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def get_setting(self, key: str) -> str:
        row = self.conn.execute(
            "SELECT value FROM settings WHERE key = ?",
            (key,),
        ).fetchone()
        if row is None:
            raise KeyError(f"Missing setting: {key}")
        return row["value"]

    def set_setting(self, key: str, value: str) -> None:
        self.conn.execute(
            """
            INSERT INTO settings (key, value)
            VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )
        self.conn.commit()

    def get_hourly_rate(self) -> float:
        return float(self.get_setting("hourly_rate"))

    def set_hourly_rate(self, rate: float) -> None:
        self.set_setting("hourly_rate", f"{rate:.2f}")

    def get_lunch_minutes(self) -> int:
        return int(self.get_setting("lunch_minutes"))

    def set_lunch_minutes(self, minutes: int) -> None:
        self.set_setting("lunch_minutes", str(minutes))

    def get_active_shift(self) -> Optional[sqlite3.Row]:
        return self.conn.execute(
            "SELECT * FROM active_shift WHERE id = 1"
        ).fetchone()

    def clock_in(self) -> datetime:
        if self.get_active_shift() is not None:
            raise RuntimeError("You are already clocked in.")

        now = datetime.now()

        self.conn.execute(
            """
            INSERT INTO active_shift (id, clock_in, hourly_rate, lunch_minutes)
            VALUES (1, ?, ?, ?)
            """,
            (
                now.isoformat(),
                self.get_hourly_rate(),
                self.get_lunch_minutes(),
            ),
        )
        self.conn.commit()
        return now

    def clock_out(self) -> Optional[dict]:
        active = self.get_active_shift()
        if active is None:
            return None

        start = datetime.fromisoformat(active["clock_in"])
        end = datetime.now()
        total_minutes = max(0, int((end - start).total_seconds() // 60))
        lunch_minutes = int(active["lunch_minutes"])
        paid_minutes = max(0, total_minutes - lunch_minutes)
        hourly_rate = float(active["hourly_rate"])
        gross_income = round((paid_minutes / 60) * hourly_rate, 2)

        self.add_work_entry(
            work_date=start.date().isoformat(),
            clock_in=start.strftime("%H:%M"),
            clock_out=end.strftime("%H:%M"),
            total_minutes=total_minutes,
            lunch_minutes=lunch_minutes,
            paid_minutes=paid_minutes,
            hourly_rate=hourly_rate,
            gross_income=gross_income,
        )

        self.conn.execute("DELETE FROM active_shift WHERE id = 1")
        self.conn.commit()

        return {
            "clock_in": start,
            "clock_out": end,
            "total_minutes": total_minutes,
            "paid_minutes": paid_minutes,
            "gross_income": gross_income,
        }

    def add_work_entry(
        self,
        work_date: str,
        clock_in: str,
        clock_out: str,
        total_minutes: int,
        lunch_minutes: int,
        paid_minutes: int,
        hourly_rate: float,
        gross_income: float,
    ) -> None:
        self.conn.execute(
            """
            INSERT INTO work_entries (
                work_date, clock_in, clock_out, total_minutes,
                lunch_minutes, paid_minutes, hourly_rate, gross_income
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                work_date,
                clock_in,
                clock_out,
                total_minutes,
                lunch_minutes,
                paid_minutes,
                hourly_rate,
                gross_income,
            ),
        )
        self.conn.commit()
        self.update_pay_periods()

    def delete_work_entry(self, entry_id: int) -> None:
        self.conn.execute("DELETE FROM work_entries WHERE id = ?", (entry_id,))
        self.conn.commit()
        self.update_pay_periods()

    def get_work_entries(self) -> list[sqlite3.Row]:
        return self.conn.execute(
            """
            SELECT *
            FROM work_entries
            ORDER BY work_date DESC, clock_in DESC
            """
        ).fetchall()

    def get_statistics(self) -> sqlite3.Row:
        return self.conn.execute(
            """
            SELECT
                COALESCE(SUM(paid_minutes), 0) AS total_minutes,
                COALESCE(SUM(gross_income), 0) AS total_income,
                COUNT(*) AS total_days
            FROM work_entries
            """
        ).fetchone()

    def get_week_statistics(self) -> sqlite3.Row:
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)

        return self.conn.execute(
            """
            SELECT
                COALESCE(SUM(paid_minutes), 0) AS total_minutes,
                COALESCE(SUM(gross_income), 0) AS total_income,
                COUNT(*) AS total_days
            FROM work_entries
            WHERE work_date BETWEEN ? AND ?
            """,
            (week_start.isoformat(), week_end.isoformat()),
        ).fetchone()

    def update_pay_periods(self) -> None:
        entries = self.conn.execute(
            "SELECT * FROM work_entries ORDER BY work_date ASC"
        ).fetchall()

        if not entries:
            return

        period_start = date.fromisoformat(entries[0]["work_date"])
        last_date = date.fromisoformat(entries[-1]["work_date"])

        while period_start <= last_date:
            period_end = period_start + timedelta(days=self.PAY_PERIOD_DAYS - 1)

            income_row = self.conn.execute(
                """
                SELECT COALESCE(SUM(gross_income), 0) AS income
                FROM work_entries
                WHERE work_date BETWEEN ? AND ?
                """,
                (period_start.isoformat(), period_end.isoformat()),
            ).fetchone()

            expected_income = float(income_row["income"])

            existing = self.conn.execute(
                """
                SELECT id, status
                FROM pay_periods
                WHERE start_date = ? AND end_date = ?
                """,
                (period_start.isoformat(), period_end.isoformat()),
            ).fetchone()

            if existing is None:
                self.conn.execute(
                    """
                    INSERT INTO pay_periods (
                        start_date, end_date, expected_income
                    )
                    VALUES (?, ?, ?)
                    """,
                    (
                        period_start.isoformat(),
                        period_end.isoformat(),
                        expected_income,
                    ),
                )
            elif existing["status"] != "paid":
                self.conn.execute(
                    """
                    UPDATE pay_periods
                    SET expected_income = ?
                    WHERE id = ?
                    """,
                    (expected_income, existing["id"]),
                )

            period_start = period_end + timedelta(days=1)

        self.conn.commit()

    def get_pay_periods(self) -> list[sqlite3.Row]:
        self.update_pay_periods()
        return self.conn.execute(
            "SELECT * FROM pay_periods ORDER BY start_date DESC"
        ).fetchall()


# Manual entry modal

class AddWorkEntryScreen(ModalScreen[Optional[dict]]):

    CSS = """
    AddWorkEntryScreen {
        align: center middle;
    }

    #dialog {
        width: 70;
        height: auto;
        border: solid $accent;
        padding: 1 2;
    }

    Input {
        margin-bottom: 1;
    }

    Button {
        margin-right: 1;
    }

    #error {
        color: red;
    }
    """

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def compose(self) -> ComposeResult:
        yield Container(
            Static("ADD WORK DAY"),
            Label("Date: YYYY-MM-DD"),
            Input(value=date.today().isoformat(), id="work_date"),
            Label("Clock In: HH:MM"),
            Input(value="07:00", id="clock_in"),
            Label("Clock Out: HH:MM"),
            Input(value="15:30", id="clock_out"),
            Label("Lunch Minutes"),
            Input(value=str(self.db.get_lunch_minutes()), id="lunch_minutes"),
            Label("Hourly Rate"),
            Input(value=f"{self.db.get_hourly_rate():.2f}", id="hourly_rate"),
            Static("", id="error"),
            Horizontal(
                Button("SAVE", id="save", variant="success"),
                Button("CANCEL", id="cancel"),
            ),
            id="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel":
            self.dismiss(None)
            return

        try:
            work_date = self.query_one("#work_date", Input).value.strip()
            clock_in = self.query_one("#clock_in", Input).value.strip()
            clock_out = self.query_one("#clock_out", Input).value.strip()
            lunch_minutes = int(
                self.query_one("#lunch_minutes", Input).value
            )
            hourly_rate = float(
                self.query_one("#hourly_rate", Input).value
            )

            date.fromisoformat(work_date)

            if lunch_minutes < 0:
                raise ValueError("Lunch cannot be negative.")
            if hourly_rate <= 0:
                raise ValueError("Hourly rate must be greater than zero.")

            total_minutes, paid_minutes, gross_income = calculate_shift(
                clock_in,
                clock_out,
                lunch_minutes,
                hourly_rate,
            )

            if paid_minutes <= 0:
                raise ValueError("Paid time must be greater than zero.")

            self.dismiss(
                {
                    "work_date": work_date,
                    "clock_in": clock_in,
                    "clock_out": clock_out,
                    "total_minutes": total_minutes,
                    "lunch_minutes": lunch_minutes,
                    "paid_minutes": paid_minutes,
                    "hourly_rate": hourly_rate,
                    "gross_income": gross_income,
                }
            )

        except ValueError as error:
            self.query_one("#error", Static).update(str(error))


# Settings modal

class SettingsScreen(ModalScreen[Optional[dict]]):

    CSS = """
    SettingsScreen {
        align: center middle;
    }

    #dialog {
        width: 70;
        height: auto;
        border: solid $accent;
        padding: 1 2;
    }

    Input {
        margin-bottom: 1;
    }

    Button {
        margin-right: 1;
    }

    #error {
        color: red;
    }
    """

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def compose(self) -> ComposeResult:
        yield Container(
            Static("SETTINGS"),
            Label("Default Hourly Rate"),
            Input(
                value=f"{self.db.get_hourly_rate():.2f}",
                id="hourly_rate",
            ),
            Label("Default Lunch Deduction in Minutes"),
            Input(
                value=str(self.db.get_lunch_minutes()),
                id="lunch_minutes",
            ),
            Static(
                "These settings apply to future manual entries "
                "and future clock-ins."
            ),
            Static("", id="error"),
            Horizontal(
                Button("SAVE", id="save", variant="success"),
                Button("CANCEL", id="cancel"),
            ),
            id="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel":
            self.dismiss(None)
            return

        try:
            hourly_rate = float(
                self.query_one("#hourly_rate", Input).value
            )
            lunch_minutes = int(
                self.query_one("#lunch_minutes", Input).value
            )

            if hourly_rate <= 0:
                raise ValueError("Hourly rate must be greater than zero.")
            if lunch_minutes < 0:
                raise ValueError("Lunch deduction cannot be negative.")

            self.dismiss(
                {
                    "hourly_rate": hourly_rate,
                    "lunch_minutes": lunch_minutes,
                }
            )

        except ValueError as error:
            self.query_one("#error", Static).update(str(error))


# Main application

class WorkPayTracker(App):

    TITLE = "Work Pay Tracker"

    CSS = """
    #clock_panel {
        border: heavy $accent;
        margin: 1;
        padding: 1;
        height: auto;
    }

    #clock_status {
        text-align: center;
        text-style: bold;
    }

    #clock_started {
        text-align: center;
    }

    #clock_elapsed {
        text-align: center;
    }

    #clock_buttons {
        height: auto;
        align: center middle;
        margin-top: 1;
    }

    #clock_buttons Button {
        margin: 0 1;
    }

    #stats {
        height: auto;
        margin: 1;
    }

    .stat {
        width: 1fr;
        border: round $accent;
        padding: 1;
        margin: 0 1;
        text-align: center;
    }

    #dashboard_buttons {
        height: auto;
        margin: 1;
    }

    #dashboard_buttons Button {
        margin-right: 1;
    }

    DataTable {
        height: 1fr;
        margin: 1;
    }

    #status {
        dock: bottom;
        height: 1;
        padding-left: 1;
    }

    #settings_info {
        padding: 2;
    }
    """

    BINDINGS = [
        ("c", "clock_in", "Clock In"),
        ("o", "clock_out", "Clock Out"),
        ("a", "add_entry", "Add Day"),
        ("s", "settings", "Settings"),
        ("r", "refresh", "Refresh"),
        ("q", "quit", "Quit"),
    ]

    def __init__(self):
        super().__init__()
        self.db = Database(DB_PATH)

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)

        with TabbedContent():
            with TabPane("Dashboard", id="dashboard_tab"):
                yield Container(
                    Static("", id="clock_status"),
                    Static("", id="clock_started"),
                    Static("", id="clock_elapsed"),
                    Horizontal(
                        Button(
                            "CLOCK IN",
                            id="clock_in_button",
                            variant="success",
                        ),
                        Button(
                            "CLOCK OUT",
                            id="clock_out_button",
                            variant="error",
                        ),
                        id="clock_buttons",
                    ),
                    id="clock_panel",
                )

                yield Horizontal(
                    Static("", id="week_stats", classes="stat"),
                    Static("", id="total_stats", classes="stat"),
                    Static("", id="rate_stats", classes="stat"),
                    id="stats",
                )

                yield Horizontal(
                    Button(
                        "ADD WORK DAY",
                        id="add_entry_button",
                        variant="success",
                    ),
                    Button("SETTINGS", id="settings_button"),
                    Button("REFRESH", id="refresh_button"),
                    id="dashboard_buttons",
                )

            with TabPane("Work Log", id="work_log_tab"):
                yield DataTable(
                    id="work_table",
                    cursor_type="row",
                )
                yield Horizontal(
                    Button(
                        "ADD WORK DAY",
                        id="add_work_log_button",
                        variant="success",
                    ),
                    Button(
                        "DELETE SELECTED",
                        id="delete_button",
                        variant="error",
                    ),
                )

            with TabPane("Pay Periods", id="pay_periods_tab"):
                yield DataTable(
                    id="pay_period_table",
                    cursor_type="row",
                )

            with TabPane("Settings", id="settings_tab"):
                yield Static("", id="settings_info")
                yield Button(
                    "EDIT SETTINGS",
                    id="edit_settings_button",
                )

        yield Static("", id="status")
        yield Footer()

    def on_mount(self) -> None:
        self.setup_tables()
        self.refresh_all()
        self.set_interval(1, self.refresh_active_shift)

    def setup_tables(self) -> None:
        work_table = self.query_one("#work_table", DataTable)
        work_table.add_columns(
            "ID",
            "Date",
            "In",
            "Out",
            "Paid",
            "Rate",
            "Income",
        )

        pay_table = self.query_one(
            "#pay_period_table",
            DataTable,
        )
        pay_table.add_columns(
            "ID",
            "Start",
            "End",
            "Expected Income",
            "Actual",
            "Status",
        )

    def set_status(self, message: str) -> None:
        self.query_one("#status", Static).update(message)

    def refresh_all(self) -> None:
        self.refresh_active_shift()
        self.refresh_dashboard()
        self.refresh_work_table()
        self.refresh_pay_periods()
        self.refresh_settings()

    def refresh_active_shift(self) -> None:
        active = self.db.get_active_shift()

        status = self.query_one("#clock_status", Static)
        started = self.query_one("#clock_started", Static)
        elapsed = self.query_one("#clock_elapsed", Static)

        clock_in_button = self.query_one(
            "#clock_in_button",
            Button,
        )
        clock_out_button = self.query_one(
            "#clock_out_button",
            Button,
        )

        if active is None:
            status.update("[bold]STATUS: CLOCKED OUT[/bold]")
            started.update("No active shift.")
            elapsed.update("")
            clock_in_button.disabled = False
            clock_out_button.disabled = True
            return

        clock_in_time = datetime.fromisoformat(active["clock_in"])
        minutes = max(
            0,
            int(
                (datetime.now() - clock_in_time).total_seconds() // 60
            ),
        )

        status.update(
            "[green][bold]STATUS: CLOCKED IN[/bold][/green]"
        )
        started.update(
            f"Started: {clock_in_time.strftime('%Y-%m-%d %H:%M:%S')}"
        )
        elapsed.update(f"Elapsed: {format_minutes(minutes)}")

        clock_in_button.disabled = True
        clock_out_button.disabled = False

    def refresh_dashboard(self) -> None:
        week = self.db.get_week_statistics()
        total = self.db.get_statistics()
        rate = self.db.get_hourly_rate()
        lunch = self.db.get_lunch_minutes()

        self.query_one("#week_stats", Static).update(
            "THIS WEEK\n"
            f"{format_minutes(week['total_minutes'])}\n"
            f"{format_money(week['total_income'])}"
        )

        self.query_one("#total_stats", Static).update(
            "ALL TIME\n"
            f"{format_minutes(total['total_minutes'])}\n"
            f"{format_money(total['total_income'])}"
        )

        self.query_one("#rate_stats", Static).update(
            "CURRENT DEFAULTS\n"
            f"{format_money(rate)}/hour\n"
            f"Lunch: {lunch} minutes"
        )

    def refresh_work_table(self) -> None:
        table = self.query_one("#work_table", DataTable)
        table.clear()

        for entry in self.db.get_work_entries():
            table.add_row(
                str(entry["id"]),
                entry["work_date"],
                entry["clock_in"],
                entry["clock_out"],
                format_minutes(entry["paid_minutes"]),
                format_money(entry["hourly_rate"]),
                format_money(entry["gross_income"]),
                key=str(entry["id"]),
            )

    def refresh_pay_periods(self) -> None:
        table = self.query_one("#pay_period_table", DataTable)
        table.clear()

        for period in self.db.get_pay_periods():
            actual = (
                format_money(period["actual_income"])
                if period["actual_income"] is not None
                else "-"
            )

            table.add_row(
                str(period["id"]),
                period["start_date"],
                period["end_date"],
                format_money(period["expected_income"]),
                actual,
                period["status"].upper(),
                key=str(period["id"]),
            )

    def refresh_settings(self) -> None:
        rate = self.db.get_hourly_rate()
        lunch = self.db.get_lunch_minutes()

        self.query_one("#settings_info", Static).update(
            "WORK PAY TRACKER SETTINGS\n\n"
            f"Default hourly rate: {format_money(rate)}\n"
            f"Default lunch deduction: {lunch} minutes\n"
            f"Pay period length: {Database.PAY_PERIOD_DAYS} days\n\n"
            "Existing completed entries preserve their "
            "recorded rate and lunch values."
        )

    def clock_in_now(self) -> None:
        try:
            now = self.db.clock_in()
            self.refresh_all()
            self.set_status(
                f"Clocked in at {now.strftime('%H:%M:%S')}"
            )
        except RuntimeError as error:
            self.set_status(str(error))

    def clock_out_now(self) -> None:
        result = self.db.clock_out()

        if result is None:
            self.set_status("You are not clocked in.")
            return

        self.refresh_all()

        self.set_status(
            f"Clocked out. Paid: "
            f"{format_minutes(result['paid_minutes'])} | "
            f"Income: {format_money(result['gross_income'])}"
        )

    def open_add_entry(self) -> None:
        self.push_screen(
            AddWorkEntryScreen(self.db),
            self.handle_new_entry,
        )

    def handle_new_entry(self, result: Optional[dict]) -> None:
        if result is None:
            return

        self.db.add_work_entry(**result)
        self.refresh_all()
        self.set_status("Work day saved.")

    def get_selected_entry_id(self) -> Optional[int]:
        table = self.query_one("#work_table", DataTable)

        if table.cursor_coordinate is None:
            return None

        try:
            row_key = table.coordinate_to_cell_key(
                table.cursor_coordinate
            ).row_key

            if row_key is None:
                return None

            return int(row_key.value)

        except Exception:
            return None

    def delete_selected_entry(self) -> None:
        entry_id = self.get_selected_entry_id()

        if entry_id is None:
            self.set_status("Select a work entry first.")
            return

        self.db.delete_work_entry(entry_id)
        self.refresh_all()
        self.set_status(f"Deleted work entry #{entry_id}.")

    def open_settings(self) -> None:
        self.push_screen(
            SettingsScreen(self.db),
            self.handle_settings,
        )

    def handle_settings(self, result: Optional[dict]) -> None:
        if result is None:
            return

        self.db.set_hourly_rate(result["hourly_rate"])
        self.db.set_lunch_minutes(result["lunch_minutes"])

        self.refresh_all()
        self.set_status(
            "Settings saved. Future entries will use them."
        )

    def action_clock_in(self) -> None:
        self.clock_in_now()

    def action_clock_out(self) -> None:
        self.clock_out_now()

    def action_add_entry(self) -> None:
        self.open_add_entry()

    def action_settings(self) -> None:
        self.open_settings()

    def action_refresh(self) -> None:
        self.refresh_all()
        self.set_status("Data refreshed.")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id

        if button_id == "clock_in_button":
            self.clock_in_now()
        elif button_id == "clock_out_button":
            self.clock_out_now()
        elif button_id in (
            "add_entry_button",
            "add_work_log_button",
        ):
            self.open_add_entry()
        elif button_id == "delete_button":
            self.delete_selected_entry()
        elif button_id in (
            "settings_button",
            "edit_settings_button",
        ):
            self.open_settings()
        elif button_id == "refresh_button":
            self.action_refresh()

    def on_unmount(self) -> None:
        self.db.close()


if __name__ == "__main__":
    WorkPayTracker().run()
