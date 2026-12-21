from dataclasses import dataclass
from typing import Literal


SeatStatus = Literal["AVAILABLE", "HELD", "BOOKED"]


@dataclass
class ShowtimeSeat:
    showtime_id: int
    screen_id: int
    seat_id: int
    status: SeatStatus = "AVAILABLE"
    hold_session_id: str | None = None
    hold_expires_at: str | None = None
