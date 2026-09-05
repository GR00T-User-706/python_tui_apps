import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from time_punch.config.settings import AppSettings
from time_punch.core.database import Database
from time_punch.core.exceptions import AlreadyClockedInError, NotClockedInError
from time_punch.services import TimePunchService


class PunchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        path = Path(self.temp.name)
        settings = AppSettings("test", path, path / "test.db")
        self.app = TimePunchService(Database(settings))
        self.admin = self.app.auth.bootstrap_admin("admin", "password123")

        self.employee = self.app.employees.create(
            self.admin,
            "E001",
            "Test User",
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_clock_in_out(self):
        start = datetime(2026, 9, 4, 13, 0, tzinfo=timezone.utc)
        end = datetime(2026, 9, 4, 21, 0, tzinfo=timezone.utc)

        self.app.punches.clock_in(self.employee.id, start)

        with self.assertRaises(AlreadyClockedInError):
            self.app.punches.clock_in(self.employee.id, start)

        self.app.punches.clock_out(self.employee.id, end)

        with self.assertRaises(NotClockedInError):
            self.app.punches.clock_out(self.employee.id, end)

        history = self.app.punches.history(self.employee.id)
        self.assertEqual(len(history), 2)


if __name__ == "__main__":
    unittest.main()
