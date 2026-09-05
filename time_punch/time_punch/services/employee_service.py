from __future__ import annotations
from ..core.authorization import require_manager

class EmployeeService:
    def __init__(self, employees):
        self.employees = employees

    def create(self, actor, name, employee_number=None):
        require_manager(actor)
        return self.employees.create(name, employee_number)

    def get(self, actor, employee_id):
        require_manager(actor)
        return self.employees.get(employee_id)

    def list(self, actor):
        require_manager(actor)
        return self.employees.list()

    def set_active(self, actor, employee_id, active):
        require_manager(actor)
        return self.employees.set_active(employee_id, active)
