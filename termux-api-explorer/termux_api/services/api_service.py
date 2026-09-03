from termux_api.backend.command_info import CommandInfo, CommandResult
from termux_api.backend.discovery import discover_termux_commands
from termux_api.backend.executor import execute_command


class TermuxAPIService:

    def get_commands(self) -> list[CommandInfo]:

        return discover_termux_commands()


    def run_command(
        self,
        command: CommandInfo,
        arguments: list[str] | None = None,
    ) -> CommandResult:

        return execute_command(
            command.path,
            arguments,
        )
