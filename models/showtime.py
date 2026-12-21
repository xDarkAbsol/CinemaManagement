from dataclasses import dataclass


@dataclass
class Showtime:
    movie_id: int
    screen_id: int
    start_time: str              # ISO 8601 datetime
    end_time: str                # ISO 8601 datetime
    showtime_id: int | None = None
    is_active: bool = True
