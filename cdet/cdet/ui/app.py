from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Static

from cdet.services.command_service import CommandService


class CDETApp(App):

	TITLE = "CDET"

	CSS = """
	#environment {
		width: 40%;
		border: solid $primary;
		padding: 1;
	}

	#workspace {
		width: 60%;
		border: solid $primary;
		padding: 1;
	}

	.title {
		text-style: bold;
	}

	.placeholder {
		color: $text-muted;
		margin-top: 1;
	}
	"""

	BINDINGS = [
		("q", "quit", "Quit"),
	]

	def __init__(self):
		super().__init__()

		self.service = CommandService()

	def compose(self) -> ComposeResult:

		yield Header()

		with Horizontal():

			with Vertical(id="environment"):

				yield Static(
					"ENVIRONMENT",
					classes="title",
				)

				yield Static(
					id="environment-info",
				)

			with Vertical(id="workspace"):

				yield Static(
					"COMMAND DISCOVERY & EXPLORATION TOOL",
					classes="title",
				)

				yield Static(
					"CDET Day One\n\n"
					"Core architecture initialized.\n\n"
					"Discovery providers will appear here.",
					classes="placeholder",
				)

		yield Footer()

	def on_mount(self):

		environment = self.service.get_environment()

		termux_status = (
			"YES"
			if environment.termux
			else "NO"
		)

		text = (
			f"System: {environment.system}\n"
			f"Release: {environment.release}\n"
			f"Machine: {environment.machine}\n"
			f"Shell: {environment.shell}\n"
			f"Termux: {termux_status}"
		)

		self.query_one(
			"#environment-info",
			Static,
		).update(text)


def run():

	CDETApp().run()
