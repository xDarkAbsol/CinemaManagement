from dataclasses import dataclass


@dataclass
class Ticket:
    booking_id: int
    showtime_id: int
    seat_id: int
    price_paise: int
    ticket_code: str
    ticket_id: int | None = None
    validated_at: str | None = None
