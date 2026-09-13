from __future__ import annotations

import os
from pathlib import Path

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Static, Tree

from filesystem.backend.filesystem import FilesystemBackend
from filesystem.services.metadata import MetadataService
from filesystem.services.viewer import FileViewer

try:
    from common.logging_config import configure_logging, get_logger
except ImportError:
    import logging

    def configure_logging(*args, **kwargs):
        return None

    def get_logger(name: str) -> logging.Logger:
        return logging.getLogger(name)


configure_logging(
    "filesystem_explorer",
    Path(__file__).resolve().parents[2] / "logs",
)
logger = get_logger(__name__)


class FilesystemExplorerApp(App):
    """Textual filesystem explorer."""

    TITLE = "Filesystem Explorer"

    CSS = """
    Screen {
        layout: vertical;
    }

    #main {
        height: 1fr;
    }

    #tree-panel {
        width: 50%;
        border: solid $accent;
    }

    #info-panel {
        width: 50%;
        border: solid $accent;
        padding: 1;
    }

    #preview {
        height: 1fr;
        overflow: auto;
        border: solid $surface;
        padding: 1;
    }

    Tree {
        width: 100%;
        height: 1fr;
    }

    Static {
        width: 100%;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("r", "refresh", "Refresh"),
        ("o", "open_selected", "Open"),
    ]

    def __init__(self, start_path: str | None = None) -> None:
        super().__init__()
        self.backend = FilesystemBackend()
        self.metadata = MetadataService()
        self.viewer = FileViewer()
        self.start_path = Path(start_path or os.getcwd()).expanduser()
        logger.info("Initializing filesystem explorer at %s", self.start_path)

    def compose(self) -> ComposeResult:
        yield Header()

        with Horizontal(id="main"):
            with Vertical(id="tree-panel"):
                # The critical fix: give the root Tree node actual path data.
                yield Tree(
                    str(self.start_path),
                    data=self.start_path,
                    id="filesystem-tree",
                )

            with Vertical(id="info-panel"):
                yield Static("Select a filesystem entry.", id="info")
                yield Static("", id="preview")

        yield Footer()

    def on_mount(self) -> None:
        tree = self.query_one("#filesystem-tree", Tree)
        tree.root.expand()
        self._populate_tree_node(tree.root)
        logger.debug("Filesystem tree initialized")

    def _populate_tree_node(self, node) -> None:
        if node.data is None:
            logger.error("Tree node has no path data: %r", node)
            return

        path = Path(node.data)

        if node.children:
            return

        logger.debug("Scanning directory: %s", path)

        try:
            entries = self.backend.list_directory(path)
        except Exception:
            logger.exception("Failed to scan directory: %s", path)
            return

        for entry in entries:
            label = f"▸ {entry.name}" if entry.is_dir else entry.name
            child = node.add(label, data=entry.path)
            child.allow_expand = entry.is_dir

    def on_tree_node_expanded(self, event: Tree.NodeExpanded) -> None:
        logger.debug("Tree node expanded: %r", event.node.data)
        self._populate_tree_node(event.node)

    def on_tree_node_selected(self, event: Tree.NodeSelected) -> None:
        if event.node.data is None:
            logger.warning("Selected tree node has no path data")
            return

        path = Path(event.node.data)
        logger.debug("Tree node selected: %s", path)
        self._show_entry(path)

    def _show_entry(self, path: Path) -> None:
        info_widget = self.query_one("#info", Static)
        preview_widget = self.query_one("#preview", Static)

        try:
            metadata = self.metadata.describe(path)
        except OSError:
            logger.exception("Unable to read metadata: %s", path)
            info_widget.update("Unable to read metadata.")
            preview_widget.update("")
            return

        info_widget.update(
            "\n".join(f"{key}: {value}" for key, value in metadata.items())
        )

        if path.is_file():
            try:
                preview = self.viewer.read_preview(path)
            except OSError:
                logger.exception("Unable to preview file: %s", path)
                preview = "Unable to preview file."

            preview_widget.update(preview)
        else:
            preview_widget.update("")

    def action_refresh(self) -> None:
        logger.info("Refresh requested")
        self.exit()

    def action_open_selected(self) -> None:
        # Deliberately remains unwired until the desired open/execute behavior
        # is defined.
        logger.debug("Open action requested")


def main() -> None:
    import sys

    start_path = sys.argv[1] if len(sys.argv) > 1 else None

    try:
        FilesystemExplorerApp(start_path).run()
    except Exception:
        logger.exception("Unhandled filesystem explorer exception")
        raise


if __name__ == "__main__":
    main()
