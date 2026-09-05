from __future__ import annotations
from ..core.auth import hash_password, verify_password
from ..core.authorization import AuthenticatedUser, Role
from ..core.exceptions import TimePunchError

class AuthenticationError(TimePunchError):
    pass

class SetupRequiredError(TimePunchError):
    pass

class AuthService:
    def __init__(self, users):
        self.users = users
        self._current_user = None

    @property
    def current_user(self):
        return self._current_user

    @property
    def setup_required(self):
        return self.users.count() == 0

    def bootstrap_admin(self, username, password, employee_id=None):
        if not self.setup_required:
            raise SetupRequiredError("Time Punch is already initialized.")
        username = username.strip()
        if not username:
            raise ValueError("Administrator username cannot be empty.")
        if len(password) < 8:
            raise ValueError("Administrator password must be at least 8 characters.")
        user = self.users.create(username, hash_password(password), Role.ADMINISTRATOR, employee_id)
        self._current_user = self._auth_user(user)
        return self._current_user

    def login(self, username, password):
        user = self.users.get_by_username(username.strip())
        if user is None or not user.active or not verify_password(password, user.password_hash):
            raise AuthenticationError("Invalid username or password.")
        self._current_user = self._auth_user(user)
        return self._current_user

    def logout(self):
        self._current_user = None

    @staticmethod
    def _auth_user(user):
        return AuthenticatedUser(user.id, user.username, user.role, user.employee_id)
