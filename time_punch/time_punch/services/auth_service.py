from __future__ import annotations

from ..core.auth import hash_password, verify_password
from ..core.authorization import (
    AuthenticatedUser,
    Role,
    require_admin,
)
from ..core.exceptions import TimePunchError


class AuthenticationError(TimePunchError):
    pass


class SetupRequiredError(TimePunchError):
    pass


class AuthService:
    def __init__(
        self,
        users,
        employees=None,
    ):
        self.users = users
        self.employees = employees
        self._current_user = None

    @property
    def current_user(self):
        return self._current_user

    @property
    def setup_required(self):
        return self.users.count() == 0

    def bootstrap_admin(
        self,
        username,
        password,
        employee_id=None,
    ):
        if not self.setup_required:
            raise SetupRequiredError(
                "Time Punch is already initialized."
            )

        username = username.strip()

        if not username:
            raise ValueError(
                "Administrator username cannot be empty."
            )

        if len(password) < 8:
            raise ValueError(
                "Administrator password must be at least 8 characters."
            )

        user = self.users.create(
            username,
            hash_password(password),
            Role.ADMINISTRATOR,
            employee_id,
        )

        self._current_user = self._auth_user(user)

        return self._current_user

    def login_employee(
        self,
        employee_id: int,
        pin: str,
    ):
        employee = self.employees.get(
            employee_id
        )

        if employee is None:
            raise AuthenticationError(
                "Employee not found."
            )

        if not employee.active:
            raise AuthenticationError(
                "Employee is inactive."
            )

        user = self.users.get_by_employee_id(
            employee_id
        )

        if (
            user is None
            or not user.active
            or not verify_password(
                pin,
                user.password_hash,
            )
        ):
            raise AuthenticationError(
                "Invalid employee PIN."
            )

        self._current_user = self._auth_user(
            user
        )

        return self._current_user

    def login(
        self,
        username,
        password,
    ):
        user = self.users.get_by_username(
            username.strip()
        )

        if (
            user is None
            or not user.active
            or not verify_password(
                password,
                user.password_hash,
            )
        ):
            raise AuthenticationError(
                "Invalid username or password."
            )

        if (
            user.employee_id is not None
            and self.employees is not None
        ):
            employee = self.employees.get(
                user.employee_id
            )

            if (
                employee is None
                or not employee.active
            ):
                raise AuthenticationError(
                    "Employee account is inactive."
                )

        self._current_user = self._auth_user(
            user
        )

        return self._current_user

    def list_accounts(self, actor):
        require_admin(actor)
        return self.users.list()

    def set_account_active(
        self,
        actor,
        user_id,
        active,
    ):
        require_admin(actor)

        if user_id == actor.user_id and not active:
            raise ValueError(
                "You cannot deactivate your own account."
            )

        return self.users.set_active(
            user_id,
            active,
        )

    def change_role(
        self,
        actor,
        user_id,
        role,
    ):
        require_admin(actor)

        if isinstance(role, str):
            role = Role(role.lower())

        if (
            user_id == actor.user_id
            and role != Role.ADMINISTRATOR
        ):
            raise ValueError(
                "You cannot remove administrator "
                "access from your own account."
            )

        return self.users.update_role(
            user_id,
            role,
        )

    def reset_password(
        self,
        actor,
        user_id,
        password,
    ):
        require_admin(actor)

        if len(password) < 8:
            raise ValueError(
                "Password must be at least 8 characters."
            )

        user = self.users.get(user_id)

        if user is None:
            raise ValueError(
                "User account not found."
            )

        with self.users.database.connect() as connection:
            connection.execute(
                """
                UPDATE users
                SET password_hash = ?
                WHERE id = ?
                """,
                (
                    hash_password(password),
                    user_id,
                ),
            )

        return self.users.get(user_id)

    def logout(self):
        self._current_user = None

    @staticmethod
    def _auth_user(user):
        return AuthenticatedUser(
            user.id,
            user.username,
            user.role,
            user.employee_id,
        )
