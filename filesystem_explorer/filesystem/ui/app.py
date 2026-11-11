from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Input, Static, Tree

from filesystem.backend.filesystem import FilesystemBackend
from filesystem.services.metadata import MetadataService
from filesystem.services.viewer import FileViewer


class FilesystemExplorerApp(App):
    TITLE = "Filesystem Explorer"
    AUTO_FOCUS = "#path-input"
    CSS = """
    #toolbar {
        height: 3;
        padding: 0 1;
        border: solid $accent;
    }
    #path-input {
        width: 1fr;
    }
    #path-input:focus {
        border: tall $accent;
    }
    #main {
        height: 1fr;
    }
    #browser {
        width: 52%;
        border: solid $accent;
    }
    #detail {
        width: 48%;
        border: solid $accent;
        padding: 1;
    }
    #info {
        height: auto;
        padding-bottom: 1;
    }
    #preview {
        height: 1fr;
        overflow: auto;
        padding: 1;
        border: solid $panel;
    }
    #status {
        height: 2;
        padding: 0 1;
        color: $text-muted;
    }
    Tree {
        height: 1fr;
        width: 100%;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("backspace", "parent", "Parent"),
        ("enter", "open_selected", "Open"),
        ("r", "refresh", "Refresh"),
        ("h", "home", "Home"),
        ("g", "root", "Root"),
        (".", "toggle_hidden", "Hidden"),
        ("s", "cycle_sort", "Sort"),
        ("c", "copy_path", "Copy path"),
        ("ctrl+l", "focus_path", "Path"),
        ("f6", "focus_path", "Path"),
        ("tab", "focus_next", "Pane"),
    ]

    SORT_MODES = ("name", "size", "modified")

    def __init__(self, start_path: str | None = None):
        super().__init__()
        self.backend = FilesystemBackend()
        self.metadata = MetadataService()
        self.viewer = FileViewer()
        self.current_path = Path(start_path or os.getcwd()).expanduser().resolve()
        self.show_hidden = False
        self.sort_mode = "name"
        self.selected_path: Path | None = None

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="toolbar"):
            yield Input(
                value=str(self.current_path),
                placeholder="Path: type a directory or file and press Enter",
                id="path-input",
                can_focus=True,
                select_on_focus=True,
            )
        with Horizontal(id="main"):
            with Vertical(id="browser"):
                tree = Tree(
                    str(self.current_path),
                    data=self.current_path,
                    id="filesystem-tree",
                )
                tree.root.allow_expand = True
                tree.root.expand()
                self._populate(tree.root)
                yield tree
            with Vertical(id="detail"):
                yield Static("Select an entry.", id="info")
                yield Static("", id="preview")
        yield Static("", id="status")
        yield Footer()

    def _entries(self, path: Path):
        entries = self.backend.list_directory(path)

        if not self.show_hidden:
            entries = [entry for entry in entries if not entry.name.startswith(".")]

        if self.sort_mode == "size":
            return sorted(
                entries,
                key=lambda entry: (
                    not entry.is_dir,
                    -(self._safe_stat(entry.path).st_size if self._safe_stat(entry.path) else 0),
                    entry.name.lower(),
                ),
            )

        if self.sort_mode == "modified":
            return sorted(
                entries,
                key=lambda entry: (
                    not entry.is_dir,
                    -(self._safe_stat(entry.path).st_mtime if self._safe_stat(entry.path) else 0),
                    entry.name.lower(),
                ),
            )

        return sorted(entries, key=lambda entry: (not entry.is_dir, entry.name.lower()))

    @staticmethod
    def _safe_stat(path: Path):
        try:
            return path.stat()
        except OSError:
            return None

    def _populate(self, node) -> None:
        for entry in self._entries(Path(node.data)):
            marker = "▸ " if entry.is_dir else "  "
            if entry.is_symlink:
                marker = "↪ "
            child = node.add(marker + entry.name, data=entry.path)
            child.allow_expand = entry.is_dir

    def _set_status(self, text: str) -> None:
        self.query_one("#status", Static).update(text)

    def _update_path_input(self) -> None:
        self.query_one("#path-input", Input).value = str(self.current_path)

    def on_mount(self) -> None:
        self._set_status(self._status_text())
        self.call_after_refresh(self._focus_path_input)

    def _focus_path_input(self) -> None:
        path_input = self.query_one("#path-input", Input)
        self.set_focus(path_input)
        path_input.cursor_position = len(path_input.value)

    def on_tree_node_expanded(self, event: Tree.NodeExpanded) -> None:
        if not event.node.children:
            self._populate(event.node)

    def on_tree_node_selected(self, event: Tree.NodeSelected) -> None:
        if event.node.data is not None:
            self.selected_path = Path(event.node.data)
            self._show_entry(self.selected_path)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        raw = event.value.strip()
        if not raw:
            return

        target = Path(raw).expanduser()

        if target.is_dir():
            if not self._directory_accessible(target):
                self._set_status(f"Directory is not accessible: {target}")
                return
            self.current_path = target.resolve()
            self.selected_path = None
            self._recompose()
            self._set_status(f"Entered {self.current_path}")
        else:
            self.selected_path = target.resolve()
            self._show_entry(self.selected_path)
            self._set_status(f"Selected {self.selected_path}")

    def _show_entry(self, path: Path) -> None:
        info = self.query_one("#info", Static)
        preview = self.query_one("#preview", Static)

        try:
            details = self.metadata.describe(path)
            if path.is_dir():
                try:
                    children = self.backend.list_directory(path)
                    visible = [
                        item
                        for item in children
                        if self.show_hidden or not item.name.startswith(".")
                    ]
                    files = sum(item.is_file for item in visible)
                    directories = sum(item.is_dir for item in visible)
                    details["Contents"] = f"{directories} directories, {files} files"
                except OSError:
                    pass

            info.update("\n".join(f"{key}: {value}" for key, value in details.items()))
        except OSError as exc:
            info.update(f"Metadata error: {exc}")
            preview.update("")
            return

        if path.is_file():
            try:
                preview.update(self.viewer.read_preview(path))
            except OSError as exc:
                preview.update(f"Unable to preview file: {exc}")
        else:
            preview.update(
                "Directory selected. Press Enter to enter it.\n"
                "Use the path bar for direct jumps."
            )

    @staticmethod
    def _directory_accessible(path: Path) -> bool:
        try:
            if not path.is_dir():
                return False
            with os.scandir(path):
                return True
        except OSError:
            return False

    def _selected_path(self) -> Path | None:
        tree = self.query_one("#filesystem-tree", Tree)
        node = tree.cursor_node
        if node and node.data:
            return Path(node.data)
        return self.selected_path

    def _recompose(self) -> None:
        self.refresh(recompose=True)
        self.call_after_refresh(self._focus_path_input)

    def _status_text(self) -> str:
        hidden = "hidden:on" if self.show_hidden else "hidden:off"
        return (
            f"{self.current_path} | sort:{self.sort_mode} | {hidden} | "
            "Enter=open  Backspace=parent  .=hidden  S=sort  C=copy"
        )

    def action_open_selected(self) -> None:
        path = self._selected_path()
        if path is None:
            return

        if path.is_dir():
            self.current_path = path.resolve()
            self.selected_path = None
            self._recompose()
        else:
            self._show_entry(path)

    def action_parent(self) -> None:
        parent = self.current_path.parent
        if parent == self.current_path:
            self._set_status(f"Already at filesystem root: {self.current_path}")
            return

        if not self._directory_accessible(parent):
            self._set_status(
                f"Parent is not accessible: {parent} | staying at {self.current_path}"
            )
            return

        self.current_path = parent
        self.selected_path = None
        self._recompose()

    def action_home(self) -> None:
        home = Path.home().resolve()
        if not self._directory_accessible(home):
            self._set_status(f"Home is not accessible: {home}")
            return
        self.current_path = home
        self.selected_path = None
        self._recompose()

    def action_root(self) -> None:
        root = Path(self.current_path.anchor or "/")
        if not self._directory_accessible(root):
            self._set_status(f"Filesystem root is not accessible: {root}")
            return
        self.current_path = root
        self.selected_path = None
        self._recompose()

    def action_toggle_hidden(self) -> None:
        self.show_hidden = not self.show_hidden
        self._recompose()

    def action_cycle_sort(self) -> None:
        index = self.SORT_MODES.index(self.sort_mode)
        self.sort_mode = self.SORT_MODES[(index + 1) % len(self.SORT_MODES)]
        self._recompose()
        self._set_status(self._status_text())

    def action_copy_path(self) -> None:
        path = self._selected_path() or self.current_path
        clipboard = shutil.which("termux-clipboard-set")

        if clipboard:
            try:
                subprocess.run(
                    [clipboard, str(path)],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                self._set_status(f"Copied: {path}")
                return
            except (OSError, subprocess.SubprocessError):
                pass

        self._set_status("Clipboard unavailable; path: " + str(path))

    def action_focus_path(self) -> None:
        path_input = self.query_one("#path-input", Input)
        self.set_focus(path_input)
        path_input.cursor_position = len(path_input.value)

    def action_refresh(self) -> None:
        self._recompose()
        self._set_status(self._status_text())


def main() -> None:
    import sys

    FilesystemExplorerApp(sys.argv[1] if len(sys.argv) > 1 else None).run()


if __name__ == "__main__":
    main()
