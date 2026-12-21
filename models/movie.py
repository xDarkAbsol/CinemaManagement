from dataclasses import dataclass

@dataclass
class Movie:
    title: str
    genre: str
    duration: int
    language: str
    release_date: str
    movie_id: int | None = None
    description: str | None = None
    is_active: bool = True