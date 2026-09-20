#!/data/data/com.termux/files/usr/bin/python
"""Expense Tracker compatibility entry point.

No arguments launches the existing Textual interface.
Subcommands: cli, tui, gui.
"""

from __future__ import annotations

import sys
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    interface = args.pop(0).lower() if args and args[0].lower() in {"cli", "tui", "gui"} else "tui"

    if interface == "cli":
        from cli.cli import main as cli_main
        return cli_main(args)

    if interface == "gui":
        from gui.gui import main as gui_main
        return gui_main()

    from tui.tui import main as tui_main
    return tui_main()


if __name__ == "__main__":
    raise SystemExit(main())
