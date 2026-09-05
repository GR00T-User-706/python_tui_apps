from dataclasses import dataclass
from datetime import datetime
from enum import Enum

class PunchType(str, Enum):
    CLOCK_IN = "CLOCK_IN"
    CLOCK_OUT = "CLOCK_OUT"

class PunchStatus(str, Enum):
    ACTIVE = "ACTIVE"
    VOID = "VOID"

@dataclass(frozen=True)
class Punch:
    id: int
    employee_id: int
    punch_type: PunchType
    timestamp: datetime
    created_at: datetime
    modified_at: datetime
    status: PunchStatus = PunchStatus.ACTIVE
