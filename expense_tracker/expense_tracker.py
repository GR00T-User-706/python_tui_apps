#!/data/data/com.termux/files/usr/bin/python
"""Expense Tracker compatibility entry point.

No arguments launches the Textual interface.
Subcommands: cli, tui, gui, widget.
"""

from __future__ import annotations

import sys
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))


def print_help() -> None:
    print("Expense Tracker")
    print()
    print("Usage:")
    print("  et                    Launch the Textual TUI")
    print("  et tui                Launch the Textual TUI")
    print("  et gui                Launch the Termux:GUI interface")
    print("  et widget WIDGET_ID   Run the Termux:GUI home-screen widget")
    print("  et cli [COMMAND]      Run the CLI")
    print("  et --help             Show this help")
    print()
    print("CLI commands:")
    print("  et cli add ...")
    print("  et cli list")
    print("  et cli summary")
    print("  et cli delete ID")
    print("  et cli --help")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)

    if args and args[0] in {"-h", "--help"}:
        print_help()
        return 0

    interface = (
        args.pop(0).lower()
        if args and args[0].lower() in {"cli", "tui", "gui", "widget"}
        else "tui"
    )

    if interface == "cli":
        from cli.cli import main as cli_main
        return cli_main(args)

    if interface == "gui":
        from gui.gui import main as gui_main
        return gui_main(args)

    if interface == "widget":
        if not args:
            print("Usage: et widget WIDGET_ID", file=sys.stderr)
            return 2
        if len(args) != 1:
            print("Usage: et widget WIDGET_ID", file=sys.stderr)
            return 2
        from gui.gui import main as gui_main
        return gui_main(["--widget-id", args[0]])

    from tui.tui import main as tui_main
    return tui_main(args)


if __name__ == "__main__":
    raise SystemExit(main())
