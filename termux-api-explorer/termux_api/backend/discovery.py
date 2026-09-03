import os
from pathlib import Path

from .command_info import CommandInfo


TERMUX_PREFIX = Path("/data/data/com.termux/files/usr/bin")


def discover_termux_commands() -> list[CommandInfo]:
    """
    Discover installed termux-* commands.
    """

    commands = []

    if not TERMUX_PREFIX.exists():
        return commands

    for path in TERMUX_PREFIX.glob("termux-*"):

        if not path.is_file():
            continue

        if not os.access(path, os.X_OK):
            continue

        commands.append(
            CommandInfo(
                name=path.name,
                path=str(path),
            )
        )

    return sorted(
        commands,
        key=lambda command: command.name,
    )
