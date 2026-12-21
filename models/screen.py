from dataclasses import dataclass


@dataclass
class Screen:
    name: str
    screen_id: int | None = None
    is_active: bool = True
