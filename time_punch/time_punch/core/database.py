from __future__ import annotations

from pathlib import Path

from ..config.settings import AppSettings, default_settings
from ..storage.repositories import EmployeeRepository, PunchRepository, UserRepository
from ..storage.sqlite import SQLiteDatabase


class Database:
    """Application database facade.

    Preserves the existing AppSettings-based construction while exposing
    repositories to the service layer.
    """

    def __init__(self, settings: AppSettings | Path | None = None):
        if settings is None:
            settings = default_settings()

        if isinstance(settings, Path):
            settings = AppSettings("Time Punch", settings.parent, settings)

        self.settings = settings
        self.sqlite = SQLiteDatabase(settings.database_path)
        self.sqlite.initialize()

        self.employees = EmployeeRepository(self.sqlite)
        self.punches = PunchRepository(self.sqlite)
        self.users = UserRepository(self.sqlite)

    def connect(self):
        return self.sqlite.connect()

    def close(self):
        # Repositories use short-lived connections, so there is no persistent
        # connection to close. Kept for facade compatibility.
        return None
