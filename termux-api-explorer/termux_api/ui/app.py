from rich.text import Text

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import (
	Footer,
	Header,
	Input,
	ListItem,
	ListView,
	Static,
)

from termux_api.backend.formatter import format_result
from termux_api.services.api_service import TermuxAPIService


class CommandItem(ListItem):

	def __init__(self, command):
		super().__init__()
		self.command = command

	def compose(self) -> ComposeResult:
		yield Static(self.command.name)


class TermuxAPIExplorer(App):

	TITLE = "Termux API Explorer"

	CSS = """
	#command-list {
		width: 35%;
	}

	#details {
		width: 65%;
		padding: 1;
	}

	#arguments {
		margin-top: 1;
	}

	#output {
		margin-top: 1;
		height: 1fr;
		border: solid green;
		padding: 1;
		overflow: auto;
	}
	"""

	BINDINGS = [
		("r", "run_command", "Run"),
		("h", "show_help", "Help"),
		("q", "quit", "Quit"),
	]

	def __init__(self):
		super().__init__()

		self.service = TermuxAPIService()
		self.commands = []
		self.selected_command = None

	def compose(self) -> ComposeResult:

		yield Header()

		with Horizontal():

			yield ListView(
				id="command-list"
			)

			with Vertical(id="details"):

				yield Static(
					"Select a Termux command",
					id="command-name",
				)

				yield Input(
					placeholder="Arguments",
					id="arguments",
				)

				yield Static(
					"Output will appear here",
					id="output",
				)

		yield Footer()

	def on_mount(self):

		self.commands = self.service.get_commands()

		command_list = self.query_one(
			"#command-list",
			ListView,
		)

		for command in self.commands:

			command_list.append(
				CommandItem(command)
			)

	def on_list_view_selected(
		self,
		event: ListView.Selected,
	):

		item = event.item

		if not isinstance(item, CommandItem):
			return

		self.selected_command = item.command

		command_name = self.query_one(
			"#command-name",
			Static,
		)

		command_name.update(
			self.selected_command.name
		)

	def action_run_command(self):

		if self.selected_command is None:

			self.notify(
				"Select a command first.",
				severity="warning",
			)

			return

		arguments_input = self.query_one(
			"#arguments",
			Input,
		)

		arguments_text = arguments_input.value.strip()

		arguments = (
			arguments_text.split()
			if arguments_text
			else []
		)

		result = self.service.run_command(
			self.selected_command,
			arguments,
		)

		formatted = format_result(result)

		output = self.query_one(
			"#output",
			Static,
		)

		output.update(
			Text(formatted)
		)

	def action_show_help(self):

		if self.selected_command is None:

			self.notify(
				"Select a command first.",
				severity="warning",
			)

			return

		result = self.service.run_command(
			self.selected_command,
			["--help"],
		)

		formatted = format_result(result)

		output = self.query_one(
			"#output",
			Static,
		)

		output.update(
			Text(formatted)
		)


def run():

	app = TermuxAPIExplorer()

	app.run()
