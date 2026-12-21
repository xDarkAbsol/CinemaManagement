
from contextlib import closing

from database.connection import create_connection
from models.movie import Movie


class MovieManager:
    def __init__(self):
        from database.schema import initialize_database
        initialize_database()

    def get_movies(self):
        return self.get_all_movies()

    def delete_movie(self, movie_id: int):
        return self.deactivate_movie(movie_id)

    def add_movie(self, movie: Movie) -> int:
        """Add a movie and return its generated ID."""

        with closing(create_connection()) as connection:
            cursor = connection.execute(
                """
                INSERT INTO movies (
                    title,
                    genre,
                    duration,
                    language,
                    release_date,
                    description,
                    is_active
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    movie.title,
                    movie.genre,
                    movie.duration,
                    movie.language,
                    movie.release_date,
                    movie.description,
                    int(movie.is_active)
                )
            )

            connection.commit()
            return cursor.lastrowid

    def get_all_movies(self, include_inactive: bool = False) -> list[Movie]:
        """Return all movies, active movies by default."""

        with closing(create_connection()) as connection:
            if include_inactive:
                rows = connection.execute(
                    "SELECT * FROM movies ORDER BY movie_id ASC"
                ).fetchall()
            else:
                rows = connection.execute(
                    """
                    SELECT * FROM movies
                    WHERE is_active = 1
                    ORDER BY movie_id ASC
                    """
                ).fetchall()

            return [
                Movie(
                    movie_id=row["movie_id"],
                    title=row["title"],
                    genre=row["genre"],
                    duration=row["duration"],
                    language=row["language"],
                    release_date=row["release_date"],
                    description=row["description"],
                    is_active=bool(row["is_active"])
                )
                for row in rows
            ]

    def get_movie(self, movie_id: int) -> Movie | None:
        """Return one movie by ID, or None if it doesn't exist."""

        with closing(create_connection()) as connection:
            row = connection.execute(
                """
                SELECT * FROM movies
                WHERE movie_id = ?
                """,
                (movie_id,)
            ).fetchone()

            if row is None:
                return None

            return Movie(
                movie_id=row["movie_id"],
                title=row["title"],
                genre=row["genre"],
                duration=row["duration"],
                language=row["language"],
                release_date=row["release_date"],
                description=row["description"],
                is_active=bool(row["is_active"])
            )

    def search_movies(self, query: str) -> list[Movie]:
        """Search active movies by title, genre or language."""

        search_term = f"%{query.strip()}%"

        with closing(create_connection()) as connection:
            rows = connection.execute(
                """
                SELECT * FROM movies
                WHERE is_active = 1
                AND (
                    title LIKE ?
                    OR genre LIKE ?
                    OR language LIKE ?
                )
                ORDER BY title
                """,
                (search_term, search_term, search_term)
            ).fetchall()

            return [
                Movie(
                    movie_id=row["movie_id"],
                    title=row["title"],
                    genre=row["genre"],
                    duration=row["duration"],
                    language=row["language"],
                    release_date=row["release_date"],
                    description=row["description"],
                    is_active=bool(row["is_active"])
                )
                for row in rows
            ]

    def update_movie(self, movie_id: int, movie: Movie) -> bool:
        """Update an existing movie. Return whether a row was updated."""

        with closing(create_connection()) as connection:
            cursor = connection.execute(
                """
                UPDATE movies
                SET title = ?,
                    genre = ?,
                    duration = ?,
                    language = ?,
                    release_date = ?,
                    description = ?,
                    is_active = ?
                WHERE movie_id = ?
                """,
                (
                    movie.title,
                    movie.genre,
                    movie.duration,
                    movie.language,
                    movie.release_date,
                    movie.description,
                    int(movie.is_active),
                    movie_id
                )
            )

            connection.commit()
            return cursor.rowcount > 0

    def deactivate_movie(self, movie_id: int) -> bool:
        """Deactivate a movie without deleting its historical records."""

        with closing(create_connection()) as connection:
            cursor = connection.execute(
                """
                UPDATE movies
                SET is_active = 0
                WHERE movie_id = ?
                """,
                (movie_id,)
            )

            connection.commit()
            return cursor.rowcount > 0
