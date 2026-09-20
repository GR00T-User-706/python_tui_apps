from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.service import ExpenseTrackerService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Personal income and expense tracker")
    sub = parser.add_subparsers(dest="command")

    add = sub.add_parser("add", help="add a transaction")
    add.add_argument("transaction_type", choices=("income", "expense"))
    add.add_argument("amount")
    add.add_argument("--date", dest="transaction_date")
    add.add_argument("--category")
    add.add_argument("--description")
    add.add_argument("--source-payee")
    add.add_argument("--payment-method")
    add.add_argument("--notes")

    sub.add_parser("list", help="list transactions")
    sub.add_parser("summary", help="show totals")

    delete = sub.add_parser("delete", help="delete a transaction")
    delete.add_argument("id", type=int)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    service = ExpenseTrackerService()
    try:
        if args.command == "add":
            transaction_id = service.add_transaction(
                args.transaction_type, args.amount, args.transaction_date,
                args.category, args.description, args.source_payee,
                args.payment_method, args.notes,
            )
            print(f"Transaction #{transaction_id} added.")
            return 0

        if args.command == "list":
            for tx in service.transactions():
                amount = service.format_cents(tx.amount_cents)
                sign = "-" if tx.transaction_type == "expense" else "+"
                print(f"{tx.id:>4}  {tx.transaction_date}  {sign}{amount:<12}  {tx.category or ''}  {tx.description or ''}")
            return 0

        if args.command == "summary":
            summary = service.summary()
            print(f"Balance:  {service.format_cents(summary.balance_cents)}")
            print(f"Income:   {service.format_cents(summary.income_cents)}")
            print(f"Expenses: {service.format_cents(summary.expense_cents)}")
            return 0

        if args.command == "delete":
            if service.transaction(args.id) is None:
                print(f"Transaction #{args.id} not found.", file=sys.stderr)
                return 1
            service.delete_transaction(args.id)
            print(f"Transaction #{args.id} deleted.")
            return 0

        parser.print_help()
        return 0
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 2
    finally:
        service.close()


if __name__ == "__main__":
    raise SystemExit(main())
