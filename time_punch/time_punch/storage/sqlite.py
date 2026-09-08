import sqlite3
from contextlib import contextmanager
from pathlib import Path


SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_number TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1
        CHECK (active IN (0, 1)),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS punches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    punch_type TEXT NOT NULL
        CHECK (punch_type IN ('CLOCK_IN', 'CLOCK_OUT')),
    timestamp TEXT NOT NULL,
    created_at TEXT NOT NULL,
    modified_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'VOID')),
    FOREIGN KEY (employee_id)
        REFERENCES employees(id)
);

CREATE INDEX IF NOT EXISTS idx_punches_employee_timestamp
ON punches(employee_id, timestamp);

CREATE INDEX IF NOT EXISTS idx_punches_employee_status
ON punches(employee_id, status);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL
        CHECK (
            role IN (
                'employee',
                'manager',
                'administrator'
            )
        ),
    employee_id INTEGER,
    active INTEGER NOT NULL DEFAULT 1
        CHECK (active IN (0, 1)),
    created_at TEXT NOT NULL,
    FOREIGN KEY (employee_id)
        REFERENCES employees(id)
);

CREATE INDEX IF NOT EXISTS idx_users_employee
ON users(employee_id);

CREATE UNIQUE INDEX IF NOT EXISTS idx_users_employee_unique
ON users(employee_id)
WHERE employee_id IS NOT NULL;
"""


class SQLiteDatabase:
    def __init__(self, path: Path):
        self.path = Path(path)

    def initialize(self) -> None:
        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with self.connect() as connection:
            connection.executescript(SCHEMA)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.path
        )

        connection.row_factory = sqlite3.Row

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        return connection

    @contextmanager
    def transaction(self):
        connection = self.connect()

        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
