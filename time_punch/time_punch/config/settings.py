from dataclasses import dataclass
from pathlib import Path
import os

@dataclass(frozen=True)
class AppSettings:
    app_name: str
    data_dir: Path
    database_path: Path

def default_settings() -> AppSettings:
    configured = os.environ.get("TIME_PUNCH_DATA_DIR")
    if configured:
        data_dir = Path(configured).expanduser()
    else:
        data_dir = Path.home() / ".time-punch"
    return AppSettings("Time Punch", data_dir, data_dir / "time_punch.db")
