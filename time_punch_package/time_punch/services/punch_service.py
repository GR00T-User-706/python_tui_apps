from datetime import datetime, timezone

from ..core.exceptions import (
    AlreadyClockedInError,
    EmployeeNotFoundError,
    InactiveEmployeeError,
    NotClockedInError,
    PunchNotFoundError,
)
from ..core.validation import ensure_utc
from ..models.punch import PunchType

class PunchService:
    def __init__(self, employees, punches):
        self.employees = employees
        self.punches = punches

    def _employee(self, employee_id: int):
        employee = self.employees.get(employee_id)
        if employee is None:
            raise EmployeeNotFoundError(f"Employee {employee_id} not found.")
        if not employee.active:
            raise InactiveEmployeeError(f"Employee {employee_id} is inactive.")
        return employee

    def status(self, employee_id: int):
        self._employee(employee_id)
        latest = self.punches.latest(employee_id)
        if latest and latest.punch_type == PunchType.CLOCK_IN:
            return latest
        return None

    def clock_in(self, employee_id: int, timestamp=None):
        self._employee(employee_id)
        if self.status(employee_id) is not None:
            raise AlreadyClockedInError("Employee is already clocked in.")
        timestamp = ensure_utc(timestamp or datetime.now(timezone.utc))
        return self.punches.create(employee_id, PunchType.CLOCK_IN, timestamp)

    def clock_out(self, employee_id: int, timestamp=None):
        self._employee(employee_id)
        if self.status(employee_id) is None:
            raise NotClockedInError("Employee is not currently clocked in.")
        timestamp = ensure_utc(timestamp or datetime.now(timezone.utc))
        return self.punches.create(employee_id, PunchType.CLOCK_OUT, timestamp)

    def history(self, employee_id: int, start=None, end=None):
        self._employee(employee_id)
        return self.punches.history(employee_id, start, end)

    def edit_punch(self, punch_id: int, timestamp):
        if self.punches.get(punch_id) is None:
            raise PunchNotFoundError(f"Punch {punch_id} not found.")
        return self.punches.update_timestamp(punch_id, ensure_utc(timestamp))
