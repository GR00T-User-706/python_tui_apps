#!/usr/bin/env python3
import socket,subprocess
from pathlib import Path
from textual.app import App,ComposeResult
from textual.widgets import Header,Footer,Static
def interfaces():
 root=Path("/sys/class/net")
 return "\n".join(p.name for p in sorted(root.iterdir())) if root.exists() else "unavailable"
def routes():
 try:return subprocess.run(["ip","route"],text=True,capture_output=True,check=False).stdout.strip() or "no route output"
 except FileNotFoundError:return "ip command unavailable"
class NetScope(App):
 TITLE="NetScope"; BINDINGS=[("q","quit","Quit"),("r","refresh","Refresh")]
 def compose(self)->ComposeResult: yield Header(); yield Static("",id="network"); yield Footer()
 def on_mount(self): self.refresh_view()
 def refresh_view(self):
  host=socket.gethostname()
  try: addr=socket.gethostbyname(host)
  except socket.gaierror: addr="unresolved"
  self.query_one("#network",Static).update(f"Hostname: {host}\nAddress: {addr}\n\nInterfaces:\n{interfaces()}\n\nRoutes:\n{routes()}")
 def action_refresh(self): self.refresh_view()
def main(): NetScope().run()
if __name__=="__main__": main()
