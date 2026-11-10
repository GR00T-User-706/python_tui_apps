#!/usr/bin/env python3
import json
from pathlib import Path
from textual.app import App,ComposeResult
from textual.widgets import Header,Footer,Static
class TaskStore:
 def __init__(self):
  self.path=Path.home()/".taskforge"/"tasks.json"; self.path.parent.mkdir(parents=True,exist_ok=True)
  try:self.items=json.loads(self.path.read_text())
  except (OSError,ValueError):self.items=[]
 def save(self):self.path.write_text(json.dumps(self.items,indent=2))
class TaskForge(App):
 TITLE="TaskForge"; BINDINGS=[("q","quit","Quit"),("r","refresh","Refresh")]
 def __init__(self):super().__init__();self.store=TaskStore()
 def compose(self)->ComposeResult:yield Header();yield Static("",id="tasks");yield Footer()
 def on_mount(self):self.refresh_view()
 def refresh_view(self):
  rows=[f"{i+1:3} [{'x' if t.get('done') else ' '}] {t.get('title','')}" for i,t in enumerate(self.store.items)]
  self.query_one("#tasks",Static).update("\n".join(rows) or "No tasks yet. The data file is ready for task-entry controls.")
 def action_refresh(self):self.refresh_view()
def main():TaskForge().run()
if __name__=="__main__":main()
