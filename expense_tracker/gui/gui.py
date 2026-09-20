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

            # Termux:GUI builds the view hierarchy by assigning parent views
            # when each child is created. The first view without a parent
            # becomes the Activity's root view.
            root = tg.LinearLayout(activity, vertical=True)

            title = tg.TextView(activity, "Expense Tracker", root)
            title.settextsize(24)
            title.setlinearlayoutparams(0)
            title.setheight(tg.View.WRAP_CONTENT)
            title.setmargin(16)

            summary_view = tg.TextView(activity, "", root)
            summary_view.setlinearlayoutparams(0)
            summary_view.setheight(tg.View.WRAP_CONTENT)
            summary_view.setmargin(16)

            add_button = tg.Button(activity, "Refresh Summary", root)
            add_button.setlinearlayoutparams(0)
            add_button.setheight(tg.View.WRAP_CONTENT)
            add_button.sendclickevent(True)

            def update_summary() -> None:
                summary = service.summary()
                summary_view.settext(
                    f"Balance: {service.format_cents(summary.balance_cents)}\\n"
                    f"Income: {service.format_cents(summary.income_cents)}\\n"
                    f"Expenses: {service.format_cents(summary.expense_cents)}"
                )

            update_summary()

            for event in connection.events():
                if event.type == tg.Event.destroy:
                    break

                if event.type == tg.Event.click and event.value["id"] == add_button:
                    update_summary()

    finally:
        service.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
