from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.service import ExpenseTrackerService


def _summary_text(service: ExpenseTrackerService) -> str:
    summary = service.summary()
    return (
        f"Balance: {service.format_cents(summary.balance_cents)}\n"
        f"Income: {service.format_cents(summary.income_cents)}\n"
        f"Expenses: {service.format_cents(summary.expense_cents)}"
    )


def _recent_text(service: ExpenseTrackerService) -> str:
    transactions = service.transactions()[:8]
    if not transactions:
        return "No transactions yet."

    lines = []
    for tx in transactions:
        sign = "-" if tx.transaction_type == "expense" else "+"
        amount = service.format_cents(tx.amount_cents)
        detail = tx.description or tx.category or tx.source_payee or ""
        lines.append(f"{tx.transaction_date}  {sign}{amount}  {detail}")
    return "\n".join(lines)


def run_activity() -> int:
    import termuxgui as tg

    service = ExpenseTrackerService()

    try:
        with tg.Connection() as connection:
            activity = tg.Activity(connection)
            root = tg.LinearLayout(activity, vertical=True)

            title = tg.TextView(activity, "Expense Tracker", root)
            title.settextsize(28)
            title.setlinearlayoutparams(0)
            title.setheight(tg.View.WRAP_CONTENT)
            title.setmargin(12)

            summary_view = tg.TextView(activity, "", root)
            summary_view.setlinearlayoutparams(0)
            summary_view.setheight(tg.View.WRAP_CONTENT)
            summary_view.setmargin(12)

            form = tg.LinearLayout(activity, root, True)
            form.setlinearlayoutparams(0)

            amount_label = tg.TextView(activity, "Amount", form)
            amount_label.setlinearlayoutparams(0)
            amount_label.setheight(tg.View.WRAP_CONTENT)

            amount = tg.EditText(
                activity,
                "",
                form,
                singleline=True,
                inputtype="numberDecimal",
            )
            amount.setlinearlayoutparams(0)
            amount.setheight(tg.View.WRAP_CONTENT)

            category = tg.EditText(
                activity,
                "",
                form,
                singleline=True,
            )
            category.setlinearlayoutparams(0)
            category.setheight(tg.View.WRAP_CONTENT)

            description = tg.EditText(
                activity,
                "",
                form,
                singleline=True,
            )
            description.setlinearlayoutparams(0)
            description.setheight(tg.View.WRAP_CONTENT)

            buttons = tg.LinearLayout(activity, form, False)
            buttons.setlinearlayoutparams(0)
            buttons.setheight(tg.View.WRAP_CONTENT)

            add_expense = tg.Button(activity, "Add Expense", buttons)
            add_income = tg.Button(activity, "Add Income", buttons)
            refresh = tg.Button(activity, "Refresh", buttons)

            status = tg.TextView(activity, "", root)
            status.setlinearlayoutparams(0)
            status.setheight(tg.View.WRAP_CONTENT)
            status.setmargin(12)

            recent = tg.TextView(activity, "", root)
            recent.setlinearlayoutparams(1)

            def refresh_display() -> None:
                summary_view.settext(_summary_text(service))
                recent.settext(_recent_text(service))

            def add_transaction(transaction_type: str) -> None:
                try:
                    transaction_id = service.add_transaction(
                        transaction_type,
                        amount.gettext(),
                        date.today().isoformat(),
                        category.gettext(),
                        description.gettext(),
                    )
                except ValueError as error:
                    status.settext(str(error))
                    return

                status.settext(f"Transaction #{transaction_id} added.")
                amount.settext("")
                category.settext("")
                description.settext("")
                refresh_display()

            refresh_display()

            for event in connection.events():
                if event.type == tg.Event.destroy and event.value["finishing"]:
                    break

                if event.type != tg.Event.click:
                    continue

                if event.value["id"] == add_expense:
                    add_transaction("expense")
                elif event.value["id"] == add_income:
                    add_transaction("income")
                elif event.value["id"] == refresh:
                    refresh_display()
                    status.settext("Summary refreshed.")

    finally:
        service.close()

    return 0


def run_widget(widget_id: str) -> int:
    import termuxgui as tg

    service = ExpenseTrackerService()

    try:
        with tg.Connection() as connection:
            remote = tg.RemoteViews(connection)
            button = remote.addButton()
            remote.setText(button, "Expense Tracker")

            def update_widget() -> None:
                remote.setText(
                    button,
                    f"Expense Tracker\n{_summary_text(service)}\n\nTap to refresh",
                )
                remote.updateWidget(widget_id)

            update_widget()

            for event in connection.events():
                if event.type == tg.Event.remoteclick:
                    if (
                        event.value.get("rid") == remote.rid
                        and event.value.get("id") == button
                    ):
                        update_widget()

    finally:
        service.close()
        try:
            remote.delete()
        except (UnboundLocalError, AttributeError):
            pass

    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        import termuxgui  # noqa: F401
    except ImportError:
        print(
            "Termux:GUI Python bindings are not installed.",
            file=sys.stderr,
        )
        return 1

    args = list(sys.argv[1:] if argv is None else argv)

    if args[:1] == ["--widget-id"] and len(args) == 2:
        return run_widget(args[1])

    if args:
        print("Usage: expense_tracker.py gui [--widget-id WIDGET_ID]", file=sys.stderr)
        return 2

    return run_activity()


if __name__ == "__main__":
    raise SystemExit(main())
