from __future__ import annotations
from dataclasses import dataclass
from enum import StrEnum

class Role(StrEnum):
    EMPLOYEE = "employee"
    MANAGER = "manager"
    ADMINISTRATOR = "administrator"

@dataclass(frozen=True)
class AuthenticatedUser:
    user_id: int
    username: str
    role: Role
    employee_id: int | None = None

    @property
    def is_admin(self) -> bool:
        return self.role == Role.ADMINISTRATOR

    @property
    def is_manager(self) -> bool:
        return self.role in (Role.MANAGER, Role.ADMINISTRATOR)

class AuthorizationError(PermissionError):
    pass

def require_authenticated(user):
    if user is None:
        raise AuthorizationError("Authentication required.")
    return user

def require_manager(user):
    user = require_authenticated(user)
    if not user.is_manager:
        raise AuthorizationError("Manager or administrator authorization required.")
    return user

def require_admin(user):
    user = require_authenticated(user)
    if not user.is_admin:
        raise AuthorizationError("Administrator authorization required.")
    return user
