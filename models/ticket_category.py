from dataclasses import dataclass


@dataclass
class TicketCategory:
    name: str
    price_paise: int
    category_id: int | None = None
    description: str | None = None
    is_active: bool = True
