from dataclasses import dataclass


@dataclass
class Seat:
    screen_id: int
    row_label: str
    seat_number: int
    category_id: int
    seat_id: int | None = None
    is_active: bool = True
