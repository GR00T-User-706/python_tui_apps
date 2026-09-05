class TimePunchError(Exception):
    """Base exception for expected application errors."""

class ValidationError(TimePunchError):
    pass

class EmployeeNotFoundError(TimePunchError):
    pass

class InactiveEmployeeError(TimePunchError):
    pass

class AlreadyClockedInError(TimePunchError):
    pass

class NotClockedInError(TimePunchError):
    pass

class PunchNotFoundError(TimePunchError):
    pass
