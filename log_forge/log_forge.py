#!/usr/bin/env python3
import sys
from pathlib import Path
from textual.app import App,ComposeResult
from textual.widgets import Header,Footer,Static
class LogForge(App):
 TITLE="LogForge"; BINDINGS=[("q","quit","Quit"),("r","refresh","Refresh")]
 def __init__(self,path,pattern=None): super().__init__(); self.path=Path(path).expanduser(); self.pattern=pattern
 def compose(self)->ComposeResult: yield Header(); yield Static("",id="log"); yield Footer()
 def on_mount(self): self.refresh_view()
 def refresh_view(self):
  try:
   if self.path.is_dir():
    files=sorted(self.path.glob("*.log"),key=lambda p:p.stat().st_mtime,reverse=True)[:100]
    text="\n".join(f"{p.name}  {p.stat().st_size} bytes" for p in files)
   else:
    lines=self.path.read_text(errors="replace").splitlines()
    if self.pattern: lines=[x for x in lines if self.pattern in x]
    text="\n".join(lines[-500:])
  except OSError as exc:text=f"error: {exc}"
  self.query_one("#log",Static).update(text or "[empty]")
 def action_refresh(self): self.refresh_view()
def main():
 a=sys.argv[1:]; LogForge(a[0] if a else ".",a[1] if len(a)>1 else None).run()
if __name__=="__main__": main()
