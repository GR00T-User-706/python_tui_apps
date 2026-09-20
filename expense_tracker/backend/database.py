from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

from .models import FinancialSummary, Transaction


class FinanceDatabase:
    """SQLite persistence used by every interface."""

    def __init__(self, database_path: Path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.database_path)
        self.connection.row_factory = sqlite3.Row
        self.create_tables()

    def create_tables(self) -> None:
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS transactions ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "transaction_type TEXT NOT NULL CHECK (transaction_type IN ('income','expense')),"
            "amount_cents INTEGER NOT NULL,"
            "transaction_date TEXT NOT NULL,"
            "category TEXT, description TEXT, source_payee TEXT, payment_method TEXT, notes TEXT,"
            "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
        self.connection.commit()

    def add_transaction(self, transaction_type: str, amount_cents: int, transaction_date: str,
                        category: Optional[str] = None, description: Optional[str] = None,
                        source_payee: Optional[str] = None, payment_method: Optional[str] = None,
                        notes: Optional[str] = None) -> int:
        cursor = self.connection.execute(
            "INSERT INTO transactions (transaction_type, amount_cents, transaction_date, category, description, source_payee, payment_method, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (transaction_type, amount_cents, transaction_date, category, description, source_payee, payment_method, notes),
        )
        self.connection.commit()
        return int(cursor.lastrowid)

    def get_transactions(self) -> list[Transaction]:
        rows = self.connection.execute("SELECT * FROM transactions ORDER BY transaction_date DESC, id DESC").fetchall()
        return [self._row_to_transaction(row) for row in rows]

    def get_transaction(self, transaction_id: int) -> Optional[Transaction]:
        row = self.connection.execute("SELECT * FROM transactions WHERE id = ?", (transaction_id,)).fetchone()
        return self._row_to_transaction(row) if row else None

    def delete_transaction(self, transaction_id: int) -> None:
        self.connection.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
        self.connection.commit()

    def get_summary(self) -> FinancialSummary:
        row = self.connection.execute(
            "SELECT COALESCE(SUM(CASE WHEN transaction_type='income' THEN amount_cents ELSE 0 END),0) AS income_cents, COALESCE(SUM(CASE WHEN transaction_type='expense' THEN amount_cents ELSE 0 END),0) AS expense_cents FROM transactions"
        ).fetchone()
        income = int(row["income_cents"])
        expense = int(row["expense_cents"])
        return FinancialSummary(income, expense, income - expense)

    @staticmethod
    def _row_to_transaction(row: sqlite3.Row) -> Transaction:
        return Transaction(
            id=int(row["id"]), transaction_type=row["transaction_type"], amount_cents=int(row["amount_cents"]),
            transaction_date=row["transaction_date"], category=row["category"], description=row["description"],
            source_payee=row["source_payee"], payment_method=row["payment_method"], notes=row["notes"],
            created_at=row["created_at"])

    def close(self) -> None:
        self.connection.close()
