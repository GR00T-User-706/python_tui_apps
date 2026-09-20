from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.service import ExpenseTrackerService
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal
from textual.screen import ModalScreen
from textual.widgets import Button, DataTable, Footer, Header, Input, Label, Select, Static, TextArea


class DeleteConfirmationScreen(ModalScreen[bool]):
    def compose(self) -> ComposeResult:
        with Container(id="delete_dialog"):
            yield Label("Delete selected transaction?")
            yield Label("This cannot be undone.")
            with Horizontal():
                yield Button("Delete", id="confirm_delete", variant="error")
                yield Button("Cancel", id="cancel_delete")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss(event.button.id == "confirm_delete")


class ExpenseTrackerTUI(App):
    TITLE = "Expense Tracker"

    CSS = """
    Screen {
        layout: vertical;
    }

    #summary {
        height: auto;
        padding: 1 2;
        border: solid $primary;
    }

    #transaction_form {
        height: auto;
        padding: 1;
        border: solid $secondary;
    }

    .form_row {
        height: auto;
    }

    Input,
    Select {
        width: 1fr;
        margin: 0 1;
    }

    TextArea {
        height: 5;
        margin: 1;
    }

    #button_row {
        height: auto;
        padding: 1;
    }

    #button_row Button {
        margin-right: 1;
    }

    #transactions {
        height: 1fr;
        margin-top: 1;
    }

    #delete_dialog {
        width: 60;
        height: auto;
        padding: 2;
        border: thick $error;
        background: $surface;
    }

    #delete_dialog Label {
        margin-bottom: 1;
    }
    """

    BINDINGS = [
        ("a", "focus_amount", "Add Transaction"),
        ("r", "refresh_data", "Refresh"),
        ("d", "delete_selected", "Delete Selected"),
        ("q", "quit", "Quit"),
    ]

    def __init__(self, service: ExpenseTrackerService | None = None):
        super().__init__()
        self.service = service or ExpenseTrackerService()

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static("Loading financial data...", id="summary")

        with Container(id="transaction_form"):
            yield Label("Add Transaction")

            with Horizontal(classes="form_row"):
                yield Select(
                    [("Expense", "expense"), ("Income", "income")],
                    value="expense",
                    id="transaction_type",
                )
                yield Input(placeholder="Amount", id="amount")
                yield Input(
                    value=date.today().isoformat(),
                    placeholder="YYYY-MM-DD",
                    id="transaction_date",
                )

            with Horizontal(classes="form_row"):
                yield Input(placeholder="Category (optional)", id="category")
                yield Input(placeholder="Source / Payee (optional)", id="source_payee")

            with Horizontal(classes="form_row"):
                yield Select(
                    [
                        ("Cash", "cash"),
                        ("Debit Card", "debit_card"),
                        ("Credit Card", "credit_card"),
                        ("Bank Transfer", "bank_transfer"),
                        ("Other", "other"),
                    ],
                    prompt="Payment Method (optional)",
                    id="payment_method",
                )
                yield Input(
                    placeholder="Description (optional)",
                    id="description",
                )

            yield TextArea(id="notes")

            with Horizontal(id="button_row"):
                yield Button("Add Transaction", id="add_transaction", variant="success")
                yield Button("Clear Form", id="clear_form")
                yield Button("Refresh", id="refresh")
                yield Button("Delete Selected", id="delete_selected", variant="error")

        yield DataTable(id="transactions", cursor_type="row")
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one("#transactions", DataTable)
        table.add_columns(
            "ID", "Type", "Amount", "Date", "Category",
            "Description", "Source / Payee", "Payment",
        )
        self.refresh_data()

    def refresh_data(self) -> None:
        self.refresh_summary()
        self.refresh_transactions()

    def refresh_summary(self) -> None:
        summary = self.service.summary()
        balance = self.service.format_cents(abs(summary.balance_cents))
        if summary.balance_cents < 0:
            balance = f"-{balance}"

        self.query_one("#summary", Static).update(
            f"BALANCE: {balance}    |    "
            f"INCOME: {self.service.format_cents(summary.income_cents)}    |    "
            f"EXPENSES: {self.service.format_cents(summary.expense_cents)}"
        )

    def refresh_transactions(self) -> None:
        table = self.query_one("#transactions", DataTable)
        table.clear()

        for transaction in self.service.transactions():
            amount = self.service.format_cents(transaction.amount_cents)
            if transaction.transaction_type == "expense":
                amount = f"-{amount}"
            else:
                amount = f"+{amount}"

            table.add_row(
                str(transaction.id),
                transaction.transaction_type.title(),
                amount,
                transaction.transaction_date,
                transaction.category or "",
                transaction.description or "",
                transaction.source_payee or "",
                transaction.payment_method or "",
                key=str(transaction.id),
            )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "add_transaction":
            self.add_transaction()
        elif event.button.id == "clear_form":
            self.clear_form()
        elif event.button.id == "refresh":
            self.refresh_data()
        elif event.button.id == "delete_selected":
            self.action_delete_selected()

    def add_transaction(self) -> None:
        try:
            transaction_id = self.service.add_transaction(
                transaction_type=str(self.query_one("#transaction_type", Select).value),
                amount=self.query_one("#amount", Input).value,
                transaction_date=self.query_one("#transaction_date", Input).value,
                category=self.query_one("#category", Input).value,
                description=self.query_one("#description", Input).value,
                source_payee=self.query_one("#source_payee", Input).value,
                payment_method=self.query_one("#payment_method", Select).value
                if isinstance(self.query_one("#payment_method", Select).value, str)
                else None,
                notes=self.query_one("#notes", TextArea).text,
            )
        except ValueError as error:
            self.notify(str(error), severity="error")
            return

        self.notify(f"Transaction #{transaction_id} added.")
        self.clear_form()
        self.refresh_data()

    def clear_form(self) -> None:
        self.query_one("#amount", Input).value = ""
        self.query_one("#transaction_date", Input).value = date.today().isoformat()
        self.query_one("#category", Input).value = ""
        self.query_one("#description", Input).value = ""
        self.query_one("#source_payee", Input).value = ""
        self.query_one("#notes", TextArea).text = ""
        self.query_one("#amount", Input).focus()

    def action_delete_selected(self) -> None:
        table = self.query_one("#transactions", DataTable)

        if table.row_count == 0:
            self.notify("No transactions to delete.", severity="warning")
            return

        try:
            row_key = table.coordinate_to_cell_key(table.cursor_coordinate).row_key
            transaction_id = int(str(row_key.value))
        except Exception:
            self.notify("Select a transaction first.", severity="warning")
            return

        self.push_screen(
            DeleteConfirmationScreen(),
            callback=lambda confirmed: self.confirm_delete(transaction_id, confirmed),
        )

    def confirm_delete(self, transaction_id: int, confirmed: bool) -> None:
        if not confirmed:
            return

        self.service.delete_transaction(transaction_id)
        self.notify(f"Transaction #{transaction_id} deleted.")
        self.refresh_data()

    def action_focus_amount(self) -> None:
        self.query_one("#amount", Input).focus()

    def action_refresh_data(self) -> None:
        self.refresh_data()

    def on_unmount(self) -> None:
        self.service.close()


def main(argv: list[str] | None = None) -> int:
    if argv:
        print("Usage: expense_tracker.py tui", file=sys.stderr)
        return 2

    ExpenseTrackerTUI().run()
    return 0


if __name__ == "__main__":
    main()
