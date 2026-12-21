from dataclasses import dataclass
from typing import Literal


BookingStatus = Literal["CONFIRMED", "CANCELLED"]


@dataclass
class Booking:
    customer_id: int
    showtime_id: int
    total_amount_paise: int
    booking_id: int | None = None
    status: BookingStatus = "CONFIRMED"
    booking_time: str | None = None
