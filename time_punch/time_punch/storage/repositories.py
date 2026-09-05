from datetime import datetime, timezone
from typing import Optional

from ..models.employee import Employee
from ..models.punch import Punch, PunchStatus, PunchType

def _datetime(value: str) -> datetime:
    return datetime.fromisoformat(value)

class EmployeeRepository:
    def __init__(self, database):
        self.database = database

    def create(self, employee_number: str, name: str) -> Employee:
        now = datetime.now(timezone.utc).isoformat()
        with self.database.connect() as connection:
            cursor = connection.execute(
                "INSERT INTO employees(employee_number, name, created_at) VALUES (?, ?, ?)",
                (employee_number, name, now),
            )
            row = connection.execute(
                "SELECT * FROM employees WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
        return self._row(row)

    def get(self, employee_id: int) -> Optional[Employee]:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM employees WHERE id = ?", (employee_id,)
            ).fetchone()
        return self._row(row) if row else None

    def get_by_number(self, employee_number: str) -> Optional[Employee]:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM employees WHERE employee_number = ?",
                (employee_number,),
            ).fetchone()
        return self._row(row) if row else None

    def list(self, include_inactive: bool = False) -> list[Employee]:
        query = "SELECT * FROM employees"
        if not include_inactive:
            query += " WHERE active = 1"
        query += " ORDER BY name COLLATE NOCASE"
        with self.database.connect() as connection:
            rows = connection.execute(query).fetchall()
        return [self._row(row) for row in rows]

    def set_active(self, employee_id: int, active: bool) -> Employee:
        with self.database.connect() as connection:
            connection.execute(
                "UPDATE employees SET active = ? WHERE id = ?",
                (int(active), employee_id),
            )
        employee = self.get(employee_id)
        if employee is None:
            raise ValueError("Employee not found.")
        return employee

    @staticmethod
    def _row(row) -> Employee:
        return Employee(
            id=row["id"],
            employee_number=row["employee_number"],
            name=row["name"],
            active=bool(row["active"]),
            created_at=_datetime(row["created_at"]),
        )

class PunchRepository:
    def __init__(self, database):
        self.database = database

    def create(self, employee_id: int, punch_type: PunchType, timestamp: datetime) -> Punch:
        now = datetime.now(timezone.utc).isoformat()
        with self.database.connect() as connection:
            cursor = connection.execute(
                """INSERT INTO punches
                (employee_id, punch_type, timestamp, created_at, modified_at)
                VALUES (?, ?, ?, ?, ?)""",
                (employee_id, punch_type.value, timestamp.isoformat(), now, now),
            )
            row = connection.execute(
                "SELECT * FROM punches WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
        return self._row(row)

    def get(self, punch_id: int) -> Optional[Punch]:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM punches WHERE id = ?", (punch_id,)
            ).fetchone()
        return self._row(row) if row else None

    def latest(self, employee_id: int) -> Optional[Punch]:
        with self.database.connect() as connection:
            row = connection.execute(
                """SELECT * FROM punches
                WHERE employee_id = ? AND status = 'ACTIVE'
                ORDER BY timestamp DESC, id DESC LIMIT 1""",
                (employee_id,),
            ).fetchone()
        return self._row(row) if row else None

    def history(self, employee_id: int, start=None, end=None) -> list[Punch]:
        query = """SELECT * FROM punches
                   WHERE employee_id = ? AND status = 'ACTIVE'"""
        params = [employee_id]
        if start is not None:
            query += " AND timestamp >= ?"
            params.append(start.astimezone(timezone.utc).isoformat())
        if end is not None:
            query += " AND timestamp < ?"
            params.append(end.astimezone(timezone.utc).isoformat())
        query += " ORDER BY timestamp, id"
        with self.database.connect() as connection:
            rows = connection.execute(query, params).fetchall()
        return [self._row(row) for row in rows]

    def update_timestamp(self, punch_id: int, timestamp: datetime) -> Punch:
        now = datetime.now(timezone.utc).isoformat()
        with self.database.connect() as connection:
            connection.execute(
                """UPDATE punches
                   SET timestamp = ?, modified_at = ?
                   WHERE id = ? AND status = 'ACTIVE'""",
                (timestamp.astimezone(timezone.utc).isoformat(), now, punch_id),
            )
        punch = self.get(punch_id)
        if punch is None:
            raise ValueError("Punch not found.")
        return punch

    def void(self, punch_id: int) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self.database.connect() as connection:
            connection.execute(
                "UPDATE punches SET status = 'VOID', modified_at = ? WHERE id = ?",
                (now, punch_id),
            )

    @staticmethod
    def _row(row) -> Punch:
        return Punch(
            id=row["id"],
            employee_id=row["employee_id"],
            punch_type=PunchType(row["punch_type"]),
            timestamp=_datetime(row["timestamp"]),
            created_at=_datetime(row["created_at"]),
            modified_at=_datetime(row["modified_at"]),
            status=PunchStatus(row["status"]),
        )
