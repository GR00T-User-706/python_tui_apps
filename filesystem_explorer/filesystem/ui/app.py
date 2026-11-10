from __future__ import annotations
import os
from pathlib import Path
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Static, Tree
from filesystem.backend.filesystem import FilesystemBackend
from filesystem.services.metadata import MetadataService
from filesystem.services.viewer import FileViewer
class FilesystemExplorerApp(App):
    TITLE="Filesystem Explorer"
    CSS="#main{height:1fr} #browser{width:50%;border:solid $accent} #detail{width:50%;border:solid $accent;padding:1} #preview{height:1fr;overflow:auto;padding:1} Tree{height:1fr;width:100%}"
    BINDINGS=[("q","quit","Quit"),("backspace","parent","Parent"),("enter","open_selected","Open"),("r","refresh","Refresh"),("h","home","Home"),(".","toggle_hidden","Hidden"),("tab","focus_next","Pane")]
    def __init__(self,start_path:str|None=None):
        super().__init__(); self.backend=FilesystemBackend(); self.metadata=MetadataService(); self.viewer=FileViewer(); self.current_path=Path(start_path or os.getcwd()).expanduser().resolve(); self.show_hidden=False
    def compose(self)->ComposeResult:
        yield Header()
        with Horizontal(id="main"):
            with Vertical(id="browser"): yield Tree(str(self.current_path),data=self.current_path,id="filesystem-tree")
            with Vertical(id="detail"): yield Static("Select an entry.",id="info"); yield Static("",id="preview")
        yield Footer()
    def on_mount(self): self._rebuild_tree()
    def _rebuild_tree(self):
        tree=self.query_one("#filesystem-tree",Tree); tree.clear(); tree.root.label=str(self.current_path); tree.root.data=self.current_path; tree.root.allow_expand=True; tree.root.expand(); self._populate(tree.root)
    def _populate(self,node):
        for entry in self.backend.list_directory(Path(node.data)):
            if not self.show_hidden and entry.name.startswith("."): continue
            child=node.add(("▸ " if entry.is_dir else "")+entry.name,data=entry.path); child.allow_expand=entry.is_dir
    def on_tree_node_expanded(self,event:Tree.NodeExpanded):
        if not event.node.children: self._populate(event.node)
    def on_tree_node_selected(self,event:Tree.NodeSelected):
        if event.node.data is not None: self._show_entry(Path(event.node.data))
    def _show_entry(self,path:Path):
        info=self.query_one("#info",Static); preview=self.query_one("#preview",Static)
        try: info.update("\n".join(f"{k}: {v}" for k,v in self.metadata.describe(path).items()))
        except OSError as exc: info.update(f"Metadata error: {exc}"); preview.update(""); return
        if path.is_file():
            try: preview.update(self.viewer.read_preview(path))
            except OSError as exc: preview.update(f"Unable to preview file: {exc}")
        else: preview.update("Directory selected. Press Enter to enter it.")
    def _selected_path(self):
        node=self.query_one("#filesystem-tree",Tree).cursor_node
        return Path(node.data) if node and node.data else None
    def action_open_selected(self):
        path=self._selected_path()
        if path is None:return
        if path.is_dir(): self.current_path=path.resolve(); self._rebuild_tree()
        else:self._show_entry(path)
    def action_parent(self):
        parent=self.current_path.parent
        if parent!=self.current_path:self.current_path=parent; self._rebuild_tree()
    def action_home(self): self.current_path=Path.home().resolve(); self._rebuild_tree()
    def action_toggle_hidden(self): self.show_hidden=not self.show_hidden; self._rebuild_tree()
    def action_refresh(self): self._rebuild_tree()
def main():
    import sys
    FilesystemExplorerApp(sys.argv[1] if len(sys.argv)>1 else None).run()
if __name__=="__main__": main()
