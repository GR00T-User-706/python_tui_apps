#!/data/data/com.termux/files/usr/bin/python
"""
Expense Tracker
===============

A self-contained Textual TUI application for tracking:

    - Income
    - Expenses
    - Cash flow
    - Optional transaction details
    - Categories
    - Payment methods
    - Sources / payees
    - Notes

Database location:

    <application_root>/data/finance.db

Designed for Termux.
"""

from __future__ import annotations

import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Optional

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal
from textual.message import Message
from textual.screen import ModalScreen
from textual.widgets import (
    Button,
    DataTable,
    Footer,
    Header,
    Input,
    Label,
    Select,
    Static,
    TextArea,
)


# ============================================================================
# APPLICATION PATHS
# ============================================================================

APP_ROOT = Path(__file__).resolve().parent
DATA_DIR = APP_ROOT / "data"
DATABASE_PATH = DATA_DIR / "finance.db"


# ============================================================================
# DATABASE
# ============================================================================


class FinanceDatabase:
    """SQLite backend for the expense tracker."""

    def __init__(self, database_path: Path = DATABASE_PATH):
        self.database_path = database_path

        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.connection = sqlite3.connect(
            self.database_path
        )

        self.connection.row_factory = sqlite3.Row

        self.create_tables()

    def create_tables(self) -> None:
        """Create the transactions table if necessary."""

        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                transaction_type TEXT NOT NULL
                    CHECK (
                        transaction_type IN (
                            'income',
                            'expense'
                        )
                    ),

                amount_cents INTEGER NOT NULL,

                transaction_date TEXT NOT NULL,

                category TEXT,
                description TEXT,
                source_payee TEXT,
                payment_method TEXT,
                notes TEXT,

                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        self.connection.commit()

    def add_transaction(
        self,
        transaction_type: str,
        amount_cents: int,
        transaction_date: str,
        category: Optional[str] = None,
        description: Optional[str] = None,
        source_payee: Optional[str] = None,
        payment_method: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> int:
        """Insert a transaction and return its ID."""

        cursor = self.connection.execute(
            """
            INSERT INTO transactions (
                transaction_type,
                amount_cents,
                transaction_date,
                category,
                description,
                source_payee,
                payment_method,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                transaction_type,
                amount_cents,
                transaction_date,
                category,
                description,
                source_payee,
                payment_method,
                notes,
            ),
        )

        self.connection.commit()

        return cursor.lastrowid

    def get_transactions(self):
        """Return all transactions, newest first."""

        cursor = self.connection.execute(
            """
            SELECT *
            FROM transactions
            ORDER BY
                transaction_date DESC,
                id DESC
            """
        )

        return cursor.fetchall()

    def get_transaction(self, transaction_id: int):
        """Return one transaction."""

        cursor = self.connection.execute(
            """
            SELECT *
            FROM transactions
            WHERE id = ?
            """,
            (transaction_id,),
        )

        return cursor.fetchone()

    def delete_transaction(
        self,
        transaction_id: int,
    ) -> None:
        """Delete one transaction."""

        self.connection.execute(
            """
            DELETE FROM transactions
            WHERE id = ?
            """,
            (transaction_id,),
        )

        self.connection.commit()

    def get_summary(self):
        """Return income, expenses, and balance."""

        cursor = self.connection.execute(
            """
            SELECT

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'income'
                            THEN amount_cents
                            ELSE 0
                        END
                    ),
                    0
                ) AS income_cents,

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'expense'
                            THEN amount_cents
                            ELSE 0
                        END
                    ),
                    0
                ) AS expense_cents

            FROM transactions
            """
        )

        row = cursor.fetchone()

        income_cents = row["income_cents"]
        expense_cents = row["expense_cents"]

        balance_cents = (
            income_cents - expense_cents
        )

        return {
            "income_cents": income_cents,
            "expense_cents": expense_cents,
            "balance_cents": balance_cents,
        }

    def close(self) -> None:
        """Close the SQLite connection."""

        self.connection.close()


# ============================================================================
# MONEY UTILITIES
# ============================================================================


def parse_money_to_cents(value: str) -> int:
    """
    Convert user-entered money into integer cents.

    Examples:

        20       -> 2000
        20.50    -> 2050
        $20.50   -> 2050
    """

    cleaned = (
        value.strip()
        .replace("$", "")
        .replace(",", "")
    )

    if not cleaned:
        raise ValueError(
            "Amount is required."
        )

    try:
        decimal_value = Decimal(cleaned)

    except InvalidOperation as error:
        raise ValueError(
            "Invalid amount."
        ) from error

    if decimal_value <= 0:
        raise ValueError(
            "Amount must be greater than zero."
        )

    cents = (
        decimal_value
        * Decimal("100")
    ).quantize(
        Decimal("1"),
        rounding=ROUND_HALF_UP,
    )

    return int(cents)


def format_cents(cents: int) -> str:
    """Convert integer cents into currency."""

    value = Decimal(cents) / Decimal(100)

    return f"${value:,.2f}"


# ============================================================================
# DELETE CONFIRMATION SCREEN
# ============================================================================


class DeleteConfirmationScreen(ModalScreen[bool]):

    def compose(self) -> ComposeResult:

        with Container(id="delete_dialog"):

            yield Label(
                "Delete selected transaction?"
            )

            yield Label(
                "This cannot be undone."
            )

            with Horizontal():

                yield Button(
                    "Delete",
                    id="confirm_delete",
                    variant="error",
                )

                yield Button(
                    "Cancel",
                    id="cancel_delete",
                )

    def on_button_pressed(
        self,
        event: Button.Pressed,
    ) -> None:

        if event.button.id == "confirm_delete":

            self.dismiss(True)

        else:

            self.dismiss(False)


# ============================================================================
# MAIN APPLICATION
# ============================================================================


class ExpenseTracker(App):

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

    def __init__(self):
        super().__init__()

        self.db = FinanceDatabase()

    # ------------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------------

    def compose(self) -> ComposeResult:

        yield Header()

        yield Static(
            "Loading financial data...",
            id="summary",
        )

        with Container(
            id="transaction_form"
        ):

            yield Label(
                "Add Transaction"
            )

            with Horizontal(
                classes="form_row"
            ):

                yield Select(
                    [
                        ("Expense", "expense"),
                        ("Income", "income"),
                    ],
                    value="expense",
                    id="transaction_type",
                )

                yield Input(
                    placeholder="Amount",
                    id="amount",
                )

                yield Input(
                    value=date.today().isoformat(),
                    placeholder="YYYY-MM-DD",
                    id="transaction_date",
                )

            with Horizontal(
                classes="form_row"
            ):

                yield Input(
                    placeholder="Category (optional)",
                    id="category",
                )

                yield Input(
                    placeholder="Source / Payee (optional)",
                    id="source_payee",
                )

            with Horizontal(
                classes="form_row"
            ):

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

            yield TextArea(
                id="notes",
            )

            with Horizontal(
                id="button_row"
            ):

                yield Button(
                    "Add Transaction",
                    id="add_transaction",
                    variant="success",
                )

                yield Button(
                    "Clear Form",
                    id="clear_form",
                )

                yield Button(
                    "Refresh",
                    id="refresh",
                )

                yield Button(
                    "Delete Selected",
                    id="delete_selected",
                    variant="error",
                )

        yield DataTable(
            id="transactions",
            cursor_type="row",
        )

        yield Footer()

    # ------------------------------------------------------------------------
    # STARTUP
    # ------------------------------------------------------------------------

    def on_mount(self) -> None:

        table = self.query_one(
            "#transactions",
            DataTable,
        )

        table.add_columns(
            "ID",
            "Type",
            "Amount",
            "Date",
            "Category",
            "Description",
            "Source / Payee",
            "Payment",
        )

        self.refresh_data()

    # ------------------------------------------------------------------------
    # SUMMARY + TABLE
    # ------------------------------------------------------------------------

    def refresh_data(self) -> None:

        self.refresh_summary()
        self.refresh_transactions()

    def refresh_summary(self) -> None:

        summary = self.db.get_summary()

        income = format_cents(
            summary["income_cents"]
        )

        expenses = format_cents(
            summary["expense_cents"]
        )

        balance_cents = (
            summary["balance_cents"]
        )

        balance = format_cents(
            abs(balance_cents)
        )

        if balance_cents < 0:

            balance_display = f"-{balance}"

        else:

            balance_display = balance

        summary_widget = self.query_one(
            "#summary",
            Static,
        )

        summary_widget.update(
            f"BALANCE: {balance_display}    |    "
            f"INCOME: {income}    |    "
            f"EXPENSES: {expenses}"
        )

    def refresh_transactions(self) -> None:

        table = self.query_one(
            "#transactions",
            DataTable,
        )

        table.clear()

        transactions = (
            self.db.get_transactions()
        )

        for transaction in transactions:

            transaction_type = (
                transaction["transaction_type"]
            )

            amount_cents = (
                transaction["amount_cents"]
            )

            amount = format_cents(
                amount_cents
            )

            if transaction_type == "expense":

                amount_display = f"-{amount}"

            else:

                amount_display = f"+{amount}"

            table.add_row(
                str(transaction["id"]),
                transaction_type.title(),
                amount_display,
                transaction["transaction_date"],
                transaction["category"] or "",
                transaction["description"] or "",
                transaction["source_payee"] or "",
                transaction["payment_method"] or "",
                key=str(transaction["id"]),
            )

    # ------------------------------------------------------------------------
    # BUTTONS
    # ------------------------------------------------------------------------

    def on_button_pressed(
        self,
        event: Button.Pressed,
    ) -> None:

        button_id = event.button.id

        if button_id == "add_transaction":

            self.add_transaction()

        elif button_id == "clear_form":

            self.clear_form()

        elif button_id == "refresh":

            self.refresh_data()

        elif button_id == "delete_selected":

            self.action_delete_selected()

    # ------------------------------------------------------------------------
    # ADD TRANSACTION
    # ------------------------------------------------------------------------

    def add_transaction(self) -> None:

        transaction_type_widget = (
            self.query_one(
                "#transaction_type",
                Select,
            )
        )

        amount_widget = self.query_one(
            "#amount",
            Input,
        )

        date_widget = self.query_one(
            "#transaction_date",
            Input,
        )

        category_widget = self.query_one(
            "#category",
            Input,
        )

        description_widget = self.query_one(
            "#description",
            Input,
        )

        source_payee_widget = self.query_one(
            "#source_payee",
            Input,
        )

        payment_method_widget = self.query_one(
            "#payment_method",
            Select,
        )

        notes_widget = self.query_one(
            "#notes",
            TextArea,
        )

        transaction_type = (
            transaction_type_widget.value
        )

        if transaction_type not in (
            "income",
            "expense",
        ):

            self.notify(
                "Select income or expense.",
                severity="error",
            )

            return

        try:

            amount_cents = (
                parse_money_to_cents(
                    amount_widget.value
                )
            )

        except ValueError as error:

            self.notify(
                str(error),
                severity="error",
            )

            amount_widget.focus()

            return

        transaction_date = (
            date_widget.value.strip()
        )

        try:

            date.fromisoformat(
                transaction_date
            )

        except ValueError:

            self.notify(
                "Date must use YYYY-MM-DD.",
                severity="error",
            )

            date_widget.focus()

            return

        category = (
            category_widget.value.strip()
            or None
        )

        description = (
            description_widget.value.strip()
            or None
        )

        source_payee = (
            source_payee_widget.value.strip()
            or None
        )

        payment_method = (
            payment_method_widget.value
        )

        if not isinstance(
            payment_method,
            str,
        ):

            payment_method = None

        notes = (
            notes_widget.text.strip()
            or None
        )

        transaction_id = (
            self.db.add_transaction(
                transaction_type=transaction_type,
                amount_cents=amount_cents,
                transaction_date=transaction_date,
                category=category,
                description=description,
                source_payee=source_payee,
                payment_method=payment_method,
                notes=notes,
            )
        )

        self.notify(
            f"Transaction #{transaction_id} added.",
        )

        self.clear_form()
        self.refresh_data()

    # ------------------------------------------------------------------------
    # CLEAR FORM
    # ------------------------------------------------------------------------

    def clear_form(self) -> None:

        self.query_one(
            "#amount",
            Input,
        ).value = ""

        self.query_one(
            "#transaction_date",
            Input,
        ).value = date.today().isoformat()

        self.query_one(
            "#category",
            Input,
        ).value = ""

        self.query_one(
            "#description",
            Input,
        ).value = ""

        self.query_one(
            "#source_payee",
            Input,
        ).value = ""

        self.query_one(
            "#notes",
            TextArea,
        ).text = ""

        self.query_one(
            "#amount",
            Input,
        ).focus()

    # ------------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------------

    def action_delete_selected(self) -> None:

        table = self.query_one(
            "#transactions",
            DataTable,
        )

        if table.row_count == 0:

            self.notify(
                "No transactions to delete.",
                severity="warning",
            )

            return

        try:

            row_key = table.coordinate_to_cell_key(
                table.cursor_coordinate
            ).row_key

            transaction_id = int(
                str(row_key.value)
            )

        except Exception:

            self.notify(
                "Select a transaction first.",
                severity="warning",
            )

            return

        self.push_screen(
            DeleteConfirmationScreen(),
            callback=lambda confirmed: (
                self.confirm_delete(
                    transaction_id,
                    confirmed,
                )
            ),
        )

    def confirm_delete(
        self,
        transaction_id: int,
        confirmed: bool,
    ) -> None:

        if not confirmed:

            return

        self.db.delete_transaction(
            transaction_id
        )

        self.notify(
            f"Transaction #{transaction_id} deleted."
        )

        self.refresh_data()

    # ------------------------------------------------------------------------
    # ACTIONS
    # ------------------------------------------------------------------------

    def action_focus_amount(self) -> None:

        self.query_one(
            "#amount",
            Input,
        ).focus()

    def action_refresh_data(self) -> None:

        self.refresh_data()

    # ------------------------------------------------------------------------
    # SHUTDOWN
    # ------------------------------------------------------------------------

    def on_unmount(self) -> None:

        self.db.close()


# ============================================================================
# ENTRY POINT
# ============================================================================


if __name__ == "__main__":

    ExpenseTracker().run()
