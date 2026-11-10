#!/usr/bin/env python3
from pathlib import Path
import os,shutil,time
from textual.app import App,ComposeResult
from textual.widgets import Header,Footer,Static
class SystemObservatory(App):
 TITLE="System Observatory"; BINDINGS=[("q","quit","Quit"),("r","refresh","Refresh")]
 def compose(self)->ComposeResult: yield Header(); yield Static("",id="dashboard"); yield Footer()
 def on_mount(self): self.set_interval(1,self.refresh_view); self.refresh_view()
 def refresh_view(self):
  try:
   m={x.split(":")[0]:int(x.split()[1])*1024 for x in Path("/proc/meminfo").read_text().splitlines() if ":" in x}
   memory=f"{m.get('MemAvailable',0)/2**30:.2f} GiB available / {m.get('MemTotal',0)/2**30:.2f} GiB"
  except Exception: memory="unavailable"
  try: load=os.getloadavg(); loadtext=" / ".join(f"{x:.2f}" for x in load)
  except OSError: loadtext="unavailable"
  d=shutil.disk_usage(Path.home())
  try: up=float(Path("/proc/uptime").read_text().split()[0])/86400; uptext=f"{up:.1f} days"
  except Exception: uptext="unavailable"
  count=len(list(Path("/proc").glob("[0-9]*"))) if Path("/proc").exists() else 0
  self.query_one("#dashboard",Static).update(f"CPU load 1/5/15m: {loadtext}\nMemory: {memory}\nUptime: {uptext}\nHome disk: {d.used/2**30:.1f} / {d.total/2**30:.1f} GiB ({d.used/d.total:.0%})\nProcesses: {count}\nUpdated: {time.strftime('%Y-%m-%d %H:%M:%S')}")
 def action_refresh(self): self.refresh_view()
def main(): SystemObservatory().run()
if __name__=="__main__": main()
