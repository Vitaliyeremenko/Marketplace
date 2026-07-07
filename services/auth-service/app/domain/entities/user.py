from dataclasses import dataclass
from datetime import datetime
from uuid import uuid4


@dataclass(frozen=True)
class User:
    id: str
    username: str
    roles: tuple[str, ...]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    @staticmethod
    def new_id() -> str:
        return str(uuid4())
