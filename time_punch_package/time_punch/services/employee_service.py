from ..core.exceptions import EmployeeNotFoundError, ValidationError
from ..core.validation import validate_employee_number, validate_name

class EmployeeService:
    def __init__(self, repository):
        self.repository = repository

    def create_employee(self, employee_number: str, name: str):
        number = validate_employee_number(employee_number)
        clean_name = validate_name(name)
        if self.repository.get_by_number(number):
            raise ValidationError(f"Employee number already exists: {number}")
        return self.repository.create(number, clean_name)

    def get(self, employee_id: int):
        employee = self.repository.get(employee_id)
        if employee is None:
            raise EmployeeNotFoundError(f"Employee {employee_id} not found.")
        return employee

    def list(self, include_inactive: bool = False):
        return self.repository.list(include_inactive)

    def set_active(self, employee_id: int, active: bool):
        self.get(employee_id)
        return self.repository.set_active(employee_id, active)
