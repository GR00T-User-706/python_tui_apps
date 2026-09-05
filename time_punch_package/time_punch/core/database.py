from ..config.settings import AppSettings, default_settings
from ..storage.repositories import EmployeeRepository, PunchRepository
from ..storage.sqlite import SQLiteDatabase

class Database:
    def __init__(self, settings: AppSettings | None = None):
        self.settings = settings or default_settings()
        self.sqlite = SQLiteDatabase(self.settings.database_path)
        self.sqlite.initialize()
        self.employees = EmployeeRepository(self.sqlite)
        self.punches = PunchRepository(self.sqlite)
