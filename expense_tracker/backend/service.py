from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Optional

from .config import DATABASE_PATH
from .database import FinanceDatabase
from .models import FinancialSummary, Transaction


class ExpenseTrackerService:
    """Business logic shared by CLI, TUI, and GUI."""

    def __init__(self, database_path: Path = DATABASE_PATH):
        self.db = FinanceDatabase(database_path)

    @staticmethod
    def parse_money_to_cents(value: str) -> int:
        cleaned = value.strip().replace("$", "").replace(",", "")
        if not cleaned:
            raise ValueError("Amount is required.")
        try:
            decimal_value = Decimal(cleaned)
        except InvalidOperation as error:
            raise ValueError("Invalid amount.") from error
        if decimal_value <= 0:
            raise ValueError("Amount must be greater than zero.")
        return int((decimal_value * Decimal("100")).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

    @staticmethod
    def format_cents(cents: int) -> str:
        return f"${(Decimal(cents) / Decimal(100)):,.2f}"

    @staticmethod
    def validate_transaction_type(value: str) -> str:
        value = value.strip().lower()
        if value not in {"income", "expense"}:
            raise ValueError("Transaction type must be income or expense.")
        return value

    @staticmethod
    def validate_date(value: str) -> str:
        value = value.strip()
        try:
            date.fromisoformat(value)
        except ValueError as error:
            raise ValueError("Date must use YYYY-MM-DD.") from error
        return value

    def add_transaction(
        self, transaction_type: str, amount: str | int,
        transaction_date: Optional[str] = None, category: Optional[str] = None,
        description: Optional[str] = None, source_payee: Optional[str] = None,
        payment_method: Optional[str] = None, notes: Optional[str] = None,
    ) -> int:
        tx_type = self.validate_transaction_type(transaction_type)
        amount_cents = amount if isinstance(amount, int) else self.parse_money_to_cents(amount)
        if amount_cents <= 0:
            raise ValueError("Amount must be greater than zero.")
        tx_date = self.validate_date(transaction_date or date.today().isoformat())
        return self.db.add_transaction(
            tx_type, amount_cents, tx_date, self._clean(category),
            self._clean(description), self._clean(source_payee),
            self._clean(payment_method), self._clean(notes),
        )

    def transactions(self) -> list[Transaction]:
        return self.db.get_transactions()

    def transaction(self, transaction_id: int) -> Optional[Transaction]:
        return self.db.get_transaction(transaction_id)

    def delete_transaction(self, transaction_id: int) -> None:
        self.db.delete_transaction(transaction_id)

    def summary(self) -> FinancialSummary:
        return self.db.get_summary()

    def close(self) -> None:
        self.db.close()

    @staticmethod
    def _clean(value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        value = value.strip()
        return value or None
