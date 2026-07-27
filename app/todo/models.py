from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Todo:
    id: int | None = None
    chat_id: int = 0
    title: str = ""
    is_completed: bool = False
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())