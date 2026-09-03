import json

from .command_info import CommandResult


def format_result(result: CommandResult) -> str:
    """
    Convert a command result into readable text.
    """

    output_parts = []

    output_parts.append(
        f"$ {result.command} {' '.join(result.arguments)}"
    )

    output_parts.append("")

    if result.stdout:

        output = format_json_if_possible(result.stdout)

        output_parts.append(output)

    if result.stderr:

        output_parts.append("STDERR:")
        output_parts.append(result.stderr)

    output_parts.append("")
    output_parts.append(
        f"Exit code: {result.return_code}"
    )

    return "\n".join(output_parts)


def format_json_if_possible(text: str) -> str:
    """
    Pretty-print JSON when possible.
    """

    try:

        data = json.loads(text)

        return json.dumps(
            data,
            indent=2,
            ensure_ascii=False,
        )

    except json.JSONDecodeError:

        return text
