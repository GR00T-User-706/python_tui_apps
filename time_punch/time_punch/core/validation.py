from datetime import datetime, timezone
from .exceptions import ValidationError

def ensure_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        raise ValidationError("Timestamp must include timezone information.")
    return value.astimezone(timezone.utc)

def validate_employee_number(value: str) -> str:
    value = value.strip()
    if not value or len(value) > 64:
        raise ValidationError("Employee number must be 1-64 characters.")
    return value

def validate_name(value: str) -> str:
    value = " ".join(value.strip().split())
    if not value or len(value) > 200:
        raise ValidationError("Employee name must be 1-200 characters.")
    return value
