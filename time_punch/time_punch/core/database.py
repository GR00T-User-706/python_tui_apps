from __future__ import annotations
import sqlite3
from ..config.settings import database_path
from ..storage.repositories import EmployeeRepository, PunchRepository, UserRepository

class Database:
    def __init__(self, path=None):
        self.path = path or database_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self._initialize_schema()
        self.employees = EmployeeRepository(self.connection)
        self.punches = PunchRepository(self.connection)
        self.users = UserRepository(self.connection)

    def _initialize_schema(self):
        self.connection.executescript("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            employee_number TEXT UNIQUE,
            active INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS punches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            punch_type TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            FOREIGN KEY (employee_id) REFERENCES employees(id)
        );
        CREATE INDEX IF NOT EXISTS idx_punches_employee_time ON punches(employee_id, timestamp);
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            employee_id INTEGER,
            active INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (employee_id) REFERENCES employees(id)
        );
        """)
        self.connection.commit()

    def close(self):
        self.connection.close()
