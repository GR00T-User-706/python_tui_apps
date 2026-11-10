#!/usr/bin/env python3
import hashlib,mimetypes,sys
from pathlib import Path
from textual.app import App,ComposeResult
from textual.widgets import Header,Footer,Static
def inspect_file(path):
 data=path.read_bytes();sample=data[:256]
 hx=" ".join(f"{b:02x}" for b in sample); ascii_view="".join(chr(b) if 32<=b<127 else "." for b in sample)
 mime=mimetypes.guess_type(path.name)[0] or "unknown"
 return f"Path: {path}\nSize: {len(data)} bytes\nMIME hint: {mime}\nSHA-256: {hashlib.sha256(data).hexdigest()}\n\nHex preview:\n{hx}\n\nASCII preview:\n{ascii_view}"
class BinaryScope(App):
 TITLE="BinaryScope";BINDINGS=[("q","quit","Quit"),("r","refresh","Refresh")]
 def __init__(self,path):super().__init__();self.path=Path(path).expanduser()
 def compose(self)->ComposeResult:yield Header();yield Static("",id="binary");yield Footer()
 def on_mount(self):self.refresh_view()
 def refresh_view(self):
  try:text=inspect_file(self.path)
  except OSError as exc:text=f"error: {exc}"
  self.query_one("#binary",Static).update(text)
 def action_refresh(self):self.refresh_view()
def main():
 if len(sys.argv)<2:raise SystemExit("usage: binary-scope FILE")
 BinaryScope(sys.argv[1]).run()
if __name__=="__main__":main()
