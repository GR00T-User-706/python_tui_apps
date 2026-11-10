#!/usr/bin/env python3
import sys
from pathlib import Path
from textual.app import App,ComposeResult
from textual.widgets import Header,Footer,Static
def sizes(root):
 rows=[]
 for p in root.iterdir():
  try:
   total=p.stat().st_size if p.is_file() else sum(x.stat().st_size for x in p.rglob("*") if x.is_file()) if p.is_dir() else 0
   rows.append((total,p))
  except OSError: pass
 return sorted(rows,reverse=True)
class DiskScope(App):
 TITLE="DiskScope"; BINDINGS=[("q","quit","Quit"),("r","refresh","Refresh")]
 def __init__(self,root): super().__init__(); self.root=Path(root).expanduser().resolve()
 def compose(self)->ComposeResult: yield Header(); yield Static("",id="sizes"); yield Footer()
 def on_mount(self): self.refresh_view()
 def refresh_view(self):
  try:text=f"Path: {self.root}\n\n" + "\n".join(f"{n/2**20:10.1f} MiB  {p}" for n,p in sizes(self.root)[:100])
  except OSError as exc:text=f"error: {exc}"
  self.query_one("#sizes",Static).update(text)
 def action_refresh(self): self.refresh_view()
def main(): DiskScope(sys.argv[1] if len(sys.argv)>1 else ".").run()
if __name__=="__main__": main()
