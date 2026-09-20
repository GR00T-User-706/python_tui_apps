"""Domain models for Expense Tracker."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Transaction:
    """A single income or expense transaction."""

    id: Optional[int]
    transaction_type: str
    amount_cents: int
    transaction_date: str
    category: Optional[str] = None
    description: Optional[str] = None
    source_payee: Optional[str] = None
    payment_method: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[str] = None


@dataclass(frozen=True)
class FinancialSummary:
    """Aggregated transaction totals."""

    income_cents: int
    expense_cents: int
    balance_cents: int
