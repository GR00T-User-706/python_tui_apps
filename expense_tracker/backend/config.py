"""Application paths and configuration."""

from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = APP_ROOT / "data"
DATABASE_PATH = DATA_DIR / "finance.db"
