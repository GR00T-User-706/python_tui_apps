from __future__ import annotations

import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.service import ExpenseTrackerService


def main() -> int:
    try:
        import termuxgui as tg
    except ImportError:
        print(
            "Termux:GUI Python bindings are not installed.",
            file=sys.stderr,
        )
        return 1

    service = ExpenseTrackerService()

    try:
        with tg.Connection() as connection:
            activity = tg.Activity(connection)

            # Termux:GUI is event-driven. The exact widget API is kept in
            # this adapter so the backend remains independent of Android.
            #
            # The adapter intentionally starts with a minimal native activity
            # and the transaction workflow will be expanded here without
            # coupling database code to Termux:GUI.
            #
            # If the installed binding exposes the widget API, we use it.
            # Otherwise the adapter reports the missing capability clearly.

            if not hasattr(tg, "Button") or not hasattr(tg, "TextView"):
                print(
                    "Installed Termux:GUI bindings do not expose the required widget API.",
                    file=sys.stderr,
                )
                return 2

            root = tg.LinearLayout(activity, orientation="vertical")
            title = tg.TextView(activity, text="Expense Tracker")
            root.add_view(title)

            summary = service.summary()
            summary_text = (
                f"Balance: {service.format_cents(summary.balance_cents)}\n"
                f"Income: {service.format_cents(summary.income_cents)}\n"
                f"Expenses: {service.format_cents(summary.expense_cents)}"
            )
            summary_view = tg.TextView(activity, text=summary_text)
            root.add_view(summary_view)

            add_button = tg.Button(activity, text="Add Transaction")
            root.add_view(add_button)

            activity.set_content_view(root)

            for event in connection.events():
                if event.type == tg.EventType.Destroy:
                    break

                if event.type == tg.EventType.Click:
                    if getattr(event, "view_id", None) == getattr(add_button, "id", None):
                        updated = service.summary()
                        summary_view.text = (
                            f"Balance: {service.format_cents(updated.balance_cents)}\n"
                            f"Income: {service.format_cents(updated.income_cents)}\n"
                            f"Expenses: {service.format_cents(updated.expense_cents)}"
                        )

    finally:
        service.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
