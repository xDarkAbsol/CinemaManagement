import sqlite3
from contextlib import closing
from database.connection import create_connection
from database.schema import initialize_database
from models.movie import Movie

class MovieManager:
    def __init__(self):
        initialize_database()

    def add_movie(self,movie):
        query = """
            INSERT INTO movies
            (title,genre,duration,language,release_date)

            VALUES (?,?,?,?,?) 
        """

        with closing(create_connection()) as connection:
            query = """
                INSERT INTO movies
                (title,genre,duration,language,release_date)
                VALUES (?,?,?,?,?) 
            """

            connection.execute(
                query,
                (
                    movie.title,
                    movie.genre,
                    movie.duration,
                    movie.language,
                    movie.release_date
                )
            )
            connection.commit()
        
    def get_movies(self):
        query = "SELECT * FROM movies"

        with closing(create_connection()) as connection:
            movies = []

            cursor = connection.execute(query)
            rows = cursor.fetchall()

            for row in rows:
                movies.append(
                    Movie(
                        movie_id = row[0],
                        title = row[1],
                        genre = row[2],
                        duration = row[3],
                        language = row[4],
                        release_date= row[5]
                    )
                )
            return movies