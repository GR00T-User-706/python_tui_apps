import subprocess

from .command_info import CommandResult


def execute_command(
    command: str,
    arguments: list[str] | None = None,
    timeout: int = 30,
) -> CommandResult:
    """
    Execute a Termux command and return structured results.
    """

    if arguments is None:
        arguments = []

    full_command = [command, *arguments]

    try:

        process = subprocess.run(
            full_command,
            capture_output=True,
            text=True,
            timeout=timeout,
        )

        return CommandResult(
            command=command,
            arguments=arguments,
            stdout=process.stdout,
            stderr=process.stderr,
            return_code=process.returncode,
        )

    except subprocess.TimeoutExpired:

        return CommandResult(
            command=command,
            arguments=arguments,
            stdout="",
            stderr=f"Command timed out after {timeout} seconds.",
            return_code=-1,
        )

    except FileNotFoundError:

        return CommandResult(
            command=command,
            arguments=arguments,
            stdout="",
            stderr=f"Command not found: {command}",
            return_code=-1,
        )

    except Exception as error:

        return CommandResult(
            command=command,
            arguments=arguments,
            stdout="",
            stderr=str(error),
            return_code=-1,
        )
