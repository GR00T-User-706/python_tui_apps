from __future__ import annotations
from dataclasses import dataclass
from ..core.authorization import Role

@dataclass(frozen=True)
class User:
    id: int
    username: str
    password_hash: str
    role: Role
    employee_id: int | None = None
    active: bool = True
