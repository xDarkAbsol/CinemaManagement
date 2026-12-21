from dataclasses import dataclass


@dataclass
class Customer:
    name: str
    email: str
    phone: str
    customer_id: int | None = None
    created_at: str | None = None
