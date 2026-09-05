from ..core.database import Database
from .employee_service import EmployeeService
from .punch_service import PunchService

class TimePunchService:
    """Stable application facade for every future interface."""

    def __init__(self, database=None):
        self.database = database or Database()
        self.employees = EmployeeService(self.database.employees)
        self.punches = PunchService(
            self.database.employees,
            self.database.punches,
        )
