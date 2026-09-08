from datetime import datetime, timezone
from typing import Optional

from ..core.authorization import Role
from ..core.validation import validate_employee_number, validate_name
from ..models.employee import Employee
from ..models.punch import Punch, PunchStatus, PunchType
from ..models.user import User


def _datetime(value: str) -> datetime:
    return datetime.fromisoformat(value)


class EmployeeRepository:
    def __init__(self, database):
        self.database = database

    def create(self, employee_number: str, name: str) -> Employee:
        employee_number = validate_employee_number(employee_number)
        name = validate_name(name)

        now = datetime.now(timezone.utc).isoformat()

        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO employees
                    (employee_number, name, created_at)
                VALUES (?, ?, ?)
                """,
                (employee_number, name, now),
            )

            row = connection.execute(
                "SELECT * FROM employees WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()

        return self._row(row)

    def create_in_connection(
        self,
        connection,
        employee_number: str,
        name: str,
    ) -> Employee:
        employee_number = validate_employee_number(employee_number)
        name = validate_name(name)

        now = datetime.now(timezone.utc).isoformat()

        cursor = connection.execute(
            """
            INSERT INTO employees
                (employee_number, name, created_at)
            VALUES (?, ?, ?)
            """,
            (employee_number, name, now),
        )

        row = connection.execute(
            "SELECT * FROM employees WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

        return self._row(row)

    def get(self, employee_id: int) -> Optional[Employee]:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM employees WHERE id = ?",
                (employee_id,),
            ).fetchone()

        return self._row(row) if row else None

    def get_by_number(
        self,
        employee_number: str,
    ) -> Optional[Employee]:
        with self.database.connect() as connection:
            row = connection.execute(
                """
                SELECT * FROM employees
                WHERE employee_number = ?
                """,
                (employee_number,),
            ).fetchone()

        return self._row(row) if row else None

    def list(
        self,
        include_inactive: bool = False,
    ) -> list[Employee]:
        query = "SELECT * FROM employees"

        if not include_inactive:
            query += " WHERE active = 1"

        query += " ORDER BY name COLLATE NOCASE"

        with self.database.connect() as connection:
            rows = connection.execute(query).fetchall()

        return [self._row(row) for row in rows]

    def update(
        self,
        employee_id: int,
        employee_number: str,
        name: str,
    ) -> Employee:
        employee_number = validate_employee_number(
            employee_number
        )
        name = validate_name(name)

        with self.database.connect() as connection:
            connection.execute(
                """
                UPDATE employees
                SET employee_number = ?, name = ?
                WHERE id = ?
                """,
                (
                    employee_number,
                    name,
                    employee_id,
                ),
            )

        employee = self.get(employee_id)

        if employee is None:
            raise ValueError("Employee not found.")

        return employee

    def update_in_connection(
        self,
        connection,
        employee_id: int,
        employee_number: str,
        name: str,
    ) -> Employee:
        employee_number = validate_employee_number(
            employee_number
        )
        name = validate_name(name)

        connection.execute(
            """
            UPDATE employees
            SET employee_number = ?, name = ?
            WHERE id = ?
            """,
            (
                employee_number,
                name,
                employee_id,
            ),
        )

        row = connection.execute(
            "SELECT * FROM employees WHERE id = ?",
            (employee_id,),
        ).fetchone()

        if row is None:
            raise ValueError("Employee not found.")

        return self._row(row)

    def set_active(
        self,
        employee_id: int,
        active: bool,
    ) -> Employee:
        with self.database.connect() as connection:
            connection.execute(
                """
                UPDATE employees
                SET active = ?
                WHERE id = ?
                """,
                (int(active), employee_id),
            )

        employee = self.get(employee_id)

        if employee is None:
            raise ValueError("Employee not found.")

        return employee

    def delete_in_connection(
        self,
        connection,
        employee_id: int,
    ) -> None:
        connection.execute(
            "DELETE FROM employees WHERE id = ?",
            (employee_id,),
        )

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

    def create(
        self,
        employee_id: int,
        punch_type: PunchType,
        timestamp: datetime,
    ) -> Punch:
        now = datetime.now(timezone.utc).isoformat()

        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO punches
                    (
                        employee_id,
                        punch_type,
                        timestamp,
                        created_at,
                        modified_at
                    )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    employee_id,
                    punch_type.value,
                    timestamp.isoformat(),
                    now,
                    now,
                ),
            )

            row = connection.execute(
                "SELECT * FROM punches WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()

        return self._row(row)

    def get(
        self,
        punch_id: int,
    ) -> Optional[Punch]:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM punches WHERE id = ?",
                (punch_id,),
            ).fetchone()

        return self._row(row) if row else None

    def latest(
        self,
        employee_id: int,
    ) -> Optional[Punch]:
        with self.database.connect() as connection:
            row = connection.execute(
                """
                SELECT * FROM punches
                WHERE employee_id = ?
                AND status = 'ACTIVE'
                ORDER BY timestamp DESC, id DESC
                LIMIT 1
                """,
                (employee_id,),
            ).fetchone()

        return self._row(row) if row else None

    def history(
        self,
        employee_id: int,
        start=None,
        end=None,
        limit=None,
    ) -> list[Punch]:
        query = """
            SELECT * FROM punches
            WHERE employee_id = ?
            AND status = 'ACTIVE'
        """

        params = [employee_id]

        if start is not None:
            query += " AND timestamp >= ?"
            params.append(
                start.astimezone(timezone.utc).isoformat()
            )

        if end is not None:
            query += " AND timestamp < ?"
            params.append(
                end.astimezone(timezone.utc).isoformat()
            )

        query += " ORDER BY timestamp, id"

        if limit is not None:
            query += " LIMIT ?"
            params.append(limit)

        with self.database.connect() as connection:
            rows = connection.execute(
                query,
                params,
            ).fetchall()

        return [self._row(row) for row in rows]

    def delete_for_employee(
        self,
        connection,
        employee_id: int,
    ) -> None:
        connection.execute(
            """
            DELETE FROM punches
            WHERE employee_id = ?
            """,
            (employee_id,),
        )

    def update_timestamp(
        self,
        punch_id: int,
        timestamp: datetime,
    ) -> Punch:
        now = datetime.now(timezone.utc).isoformat()

        with self.database.connect() as connection:
            connection.execute(
                """
                UPDATE punches
                SET timestamp = ?, modified_at = ?
                WHERE id = ?
                AND status = 'ACTIVE'
                """,
                (
                    timestamp.astimezone(
                        timezone.utc
                    ).isoformat(),
                    now,
                    punch_id,
                ),
            )

        punch = self.get(punch_id)

        if punch is None:
            raise ValueError("Punch not found.")

        return punch

    def void(self, punch_id: int) -> None:
        now = datetime.now(timezone.utc).isoformat()

        with self.database.connect() as connection:
            connection.execute(
                """
                UPDATE punches
                SET status = 'VOID',
                    modified_at = ?
                WHERE id = ?
                """,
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


class UserRepository:
    def __init__(self, database):
        self.database = database

    def count(self) -> int:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS count FROM users"
            ).fetchone()

        return int(row["count"])

    def create(
        self,
        username,
        password_hash,
        role: Role,
        employee_id=None,
    ) -> User:
        username = username.strip()

        if not username:
            raise ValueError(
                "Username cannot be empty."
            )

        now = datetime.now(timezone.utc).isoformat()

        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO users
                    (
                        username,
                        password_hash,
                        role,
                        employee_id,
                        created_at
                    )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    username,
                    password_hash,
                    role.value,
                    employee_id,
                    now,
                ),
            )

            row = connection.execute(
                "SELECT * FROM users WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()

        return self._row(row)

    def create_in_connection(
        self,
        connection,
        username,
        password_hash,
        role: Role,
        employee_id=None,
    ) -> User:
        username = username.strip()

        if not username:
            raise ValueError(
                "Username cannot be empty."
            )

        now = datetime.now(timezone.utc).isoformat()

        cursor = connection.execute(
            """
            INSERT INTO users
                (
                    username,
                    password_hash,
                    role,
                    employee_id,
                    created_at
                )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                username,
                password_hash,
                role.value,
                employee_id,
                now,
            ),
        )

        row = connection.execute(
            "SELECT * FROM users WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

        return self._row(row)

    def get_by_username(
        self,
        username: str,
    ) -> Optional[User]:
        with self.database.connect() as connection:
            row = connection.execute(
                """
                SELECT * FROM users
                WHERE username = ?
                """,
                (username,),
            ).fetchone()

        return self._row(row) if row else None

    def get_by_employee_id(
        self,
        employee_id: int,
    ) -> Optional[User]:
        with self.database.connect() as connection:
            row = connection.execute(
                """
                SELECT * FROM users
                WHERE employee_id = ?
                """,
                (employee_id,),
            ).fetchone()

        return self._row(row) if row else None

    def get(
        self,
        user_id: int,
    ) -> Optional[User]:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()

        return self._row(row) if row else None

    def list(self) -> list[User]:
        with self.database.connect() as connection:
            rows = connection.execute(
                """
                SELECT * FROM users
                ORDER BY username
                """
            ).fetchall()

        return [self._row(row) for row in rows]

    def update_username(
        self,
        user_id: int,
        username: str,
    ) -> User:
        username = username.strip()

        if not username:
            raise ValueError(
                "Username cannot be empty."
            )

        with self.database.connect() as connection:
            connection.execute(
                """
                UPDATE users
                SET username = ?
                WHERE id = ?
                """,
                (username, user_id),
            )

        user = self.get(user_id)

        if user is None:
            raise ValueError("User not found.")

        return user

    def update_role(
        self,
        user_id: int,
        role: Role,
    ) -> User:
        with self.database.connect() as connection:
            connection.execute(
                """
                UPDATE users
                SET role = ?
                WHERE id = ?
                """,
                (role.value, user_id),
            )

        user = self.get(user_id)

        if user is None:
            raise ValueError("User not found.")

        return user

    def set_active(
        self,
        user_id: int,
        active: bool,
    ) -> User:
        with self.database.connect() as connection:
            connection.execute(
                """
                UPDATE users
                SET active = ?
                WHERE id = ?
                """,
                (int(active), user_id),
            )

        user = self.get(user_id)

        if user is None:
            raise ValueError("User not found.")

        return user

    def delete_for_employee(
        self,
        connection,
        employee_id: int,
    ) -> None:
        connection.execute(
            """
            DELETE FROM users
            WHERE employee_id = ?
            """,
            (employee_id,),
        )

    def set_employee(
        self,
        user_id: int,
        employee_id: Optional[int],
    ) -> User:
        with self.database.connect() as connection:
            connection.execute(
                """
                UPDATE users
                SET employee_id = ?
                WHERE id = ?
                """,
                (employee_id, user_id),
            )

        user = self.get(user_id)

        if user is None:
            raise ValueError("User not found.")

        return user

    @staticmethod
    def _row(row) -> User:
        return User(
            id=row["id"],
            username=row["username"],
            password_hash=row["password_hash"],
            role=Role(row["role"]),
            employee_id=row["employee_id"],
            active=bool(row["active"]),
        )
