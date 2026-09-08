from __future__ import annotations

from ..core.database import Database
from .auth_service import AuthService
from .employee_service import EmployeeService
from .punch_service import PunchService


class TimePunchService:
    def __init__(self, database=None):
        self.database = database or Database()

        self.auth = AuthService(
            self.database.users,
            self.database.employees,
        )

        self.employees = EmployeeService(
            self.database.employees,
            self.database.users,
            self.database,
        )

        self.punches = PunchService(
            self.database.employees,
            self.database.punches,
        )

    @property
    def current_user(self):
        return self.auth.current_user

    @property
    def setup_required(self):
        return self.auth.setup_required
