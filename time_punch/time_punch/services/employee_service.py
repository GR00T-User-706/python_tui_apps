from __future__ import annotations

from ..core.auth import hash_password
from ..core.authorization import (
    Role,
    require_admin,
    require_manager,
)
from ..core.validation import (
    validate_employee_number,
    validate_name,
)


class EmployeeService:
    """Employee lifecycle and employee-login management."""

    def __init__(
        self,
        employees,
        users,
        database,
    ):
        self.employees = employees
        self.users = users
        self.database = database

    def create(
        self,
        actor,
        employee_number: str,
        name: str,
        pin: str,
        role: Role = Role.EMPLOYEE,
    ):
        require_manager(actor)

        employee_number = validate_employee_number(
            employee_number
        )

        name = validate_name(name)

        self._validate_pin(pin)

        if isinstance(role, str):
            role = Role(role.lower())

        if role == Role.ADMINISTRATOR:
            require_admin(actor)

        if self.employees.get_by_number(
            employee_number
        ) is not None:
            raise ValueError(
                f"Employee number "
                f"'{employee_number}' already exists."
            )

        if self.users.get_by_username(name) is not None:
            raise ValueError(
                f"An account named '{name}' already exists."
            )

        with self.database.sqlite.transaction() as connection:
            employee = self.employees.create_in_connection(
                connection,
                employee_number,
                name,
            )

            account = self.users.create_in_connection(
                connection,
                name,
                hash_password(pin),
                role,
                employee.id,
            )

        return employee, account

    def create_login(
        self,
        actor,
        employee_id: int,
        pin: str,
    ):
        require_manager(actor)

        employee = self.employees.get(employee_id)

        if employee is None:
            raise ValueError(
                f"Employee {employee_id} not found."
            )

        if self.users.get_by_employee_id(
            employee_id
        ) is not None:
            raise ValueError(
                "This employee already has a login."
            )

        if self.users.get_by_username(
            employee.name
        ) is not None:
            raise ValueError(
                f"An account named '{employee.name}' "
                "already exists."
            )

        self._validate_pin(pin)

        return self.users.create(
            employee.name,
            hash_password(pin),
            Role.EMPLOYEE,
            employee.id,
        )

    def get(
        self,
        actor,
        employee_id: int,
    ):
        require_manager(actor)

        employee = self.employees.get(employee_id)

        if employee is None:
            raise ValueError(
                f"Employee {employee_id} not found."
            )

        return employee

    def list(
        self,
        actor,
        include_inactive: bool = True,
    ):
        require_manager(actor)

        return self.employees.list(
            include_inactive=include_inactive
        )

    def update(
        self,
        actor,
        employee_id: int,
        employee_number: str,
        name: str,
    ):
        require_manager(actor)

        employee = self.employees.get(employee_id)

        if employee is None:
            raise ValueError(
                f"Employee {employee_id} not found."
            )

        employee_number = validate_employee_number(
            employee_number
        )

        name = validate_name(name)

        existing_number = (
            self.employees.get_by_number(
                employee_number
            )
        )

        if (
            existing_number is not None
            and existing_number.id != employee_id
        ):
            raise ValueError(
                f"Employee number "
                f"'{employee_number}' already exists."
            )

        account = self.users.get_by_employee_id(
            employee_id
        )

        existing_name = self.users.get_by_username(
            name
        )

        if (
            existing_name is not None
            and (
                account is None
                or existing_name.id != account.id
            )
        ):
            raise ValueError(
                f"An account named '{name}' "
                "already exists."
            )

        with self.database.sqlite.transaction() as connection:
            employee = (
                self.employees.update_in_connection(
                    connection,
                    employee_id,
                    employee_number,
                    name,
                )
            )

            if account is not None:
                connection.execute(
                    """
                    UPDATE users
                    SET username = ?
                    WHERE id = ?
                    """,
                    (name, account.id),
                )

        return employee

    def set_active(
        self,
        actor,
        employee_id: int,
        active: bool,
    ):
        require_manager(actor)

        employee = self.employees.get(employee_id)

        if employee is None:
            raise ValueError(
                f"Employee {employee_id} not found."
            )

        with self.database.sqlite.transaction() as connection:
            connection.execute(
                """
                UPDATE employees
                SET active = ?
                WHERE id = ?
                """,
                (int(active), employee_id),
            )

            connection.execute(
                """
                UPDATE users
                SET active = ?
                WHERE employee_id = ?
                """,
                (int(active), employee_id),
            )

        return self.employees.get(employee_id)

    def delete(
        self,
        actor,
        employee_id: int,
        confirmation: str,
    ):
        require_admin(actor)

        if confirmation != "DELETE":
            raise ValueError(
                "Permanent deletion requires typing DELETE."
            )

        employee = self.employees.get(employee_id)

        if employee is None:
            raise ValueError(
                f"Employee {employee_id} not found."
            )

        with self.database.sqlite.transaction() as connection:
            self.users.delete_for_employee(
                connection,
                employee_id,
            )

            self.database.punches.delete_for_employee(
                connection,
                employee_id,
            )

            self.employees.delete_in_connection(
                connection,
                employee_id,
            )

        return employee

    def account(
        self,
        actor,
        employee_id: int,
    ):
        require_manager(actor)

        account = self.users.get_by_employee_id(
            employee_id
        )

        if account is None:
            raise ValueError(
                f"Employee {employee_id} has no login."
            )

        return account

    @staticmethod
    def _validate_pin(pin: str):
        if not pin.isdigit() or len(pin) != 4:
            raise ValueError(
                "Employee PIN must be exactly 4 digits."
            )
