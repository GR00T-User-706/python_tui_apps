import tempfile
import unittest
from pathlib import Path

from time_punch.config.settings import AppSettings
from time_punch.core.authorization import AuthorizationError, Role
from time_punch.core.database import Database
from time_punch.services import TimePunchService
from time_punch.services.auth_service import AuthenticationError


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        settings = AppSettings("test", root, root / "test.db")
        self.app = TimePunchService(Database(settings))

    def tearDown(self):
        self.temp.cleanup()

    def test_first_run_bootstraps_administrator(self):
        self.assertTrue(self.app.setup_required)
        user = self.app.auth.bootstrap_admin("admin", "password123")
        self.assertEqual(user.role, Role.ADMINISTRATOR)
        self.assertFalse(self.app.setup_required)

    def test_password_authentication(self):
        self.app.auth.bootstrap_admin("admin", "password123")
        self.app.auth.logout()
        user = self.app.auth.login("admin", "password123")
        self.assertEqual(user.username, "admin")
        with self.assertRaises(AuthenticationError):
            self.app.auth.login("admin", "wrong-password")

    def test_employee_management_requires_manager(self):
        admin = self.app.auth.bootstrap_admin("admin", "password123")
        employee = self.app.employees.create(admin, "E001", "Test User")
        self.assertEqual(employee.name, "Test User")

        self.app.auth.logout()
        with self.assertRaises(AuthorizationError):
            self.app.employees.list(None)


if __name__ == "__main__":
    unittest.main()
