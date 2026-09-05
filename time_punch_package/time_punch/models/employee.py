from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass(frozen=True)
class Employee:
    id: int
    employee_number: str
    name: str
    active: bool = True
    created_at: Optional[datetime] = None
