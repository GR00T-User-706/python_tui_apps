from __future__ import annotations

from ..core.authorization import require_manager
from ..core.validation import validate_employee_number, validate_name


class EmployeeService:
    """Business operations for employee records.

    All public employee-administration methods require an authenticated
    manager or administrator.
    """

    def __init__(self, employees):
        self.employees = employees

    def create(self, actor, employee_number: str, name: str):
        require_manager(actor)
        return self.employees.create(
            validate_employee_number(employee_number),
            validate_name(name),
        )

    def get(self, actor, employee_id: int):
        require_manager(actor)
        employee = self.employees.get(employee_id)
        if employee is None:
            raise ValueError(f"Employee {employee_id} not found.")
        return employee

    def list(self, actor, include_inactive: bool = True):
        require_manager(actor)
        return self.employees.list(include_inactive=include_inactive)

    def set_active(self, actor, employee_id: int, active: bool):
        require_manager(actor)
        return self.employees.set_active(employee_id, active)
