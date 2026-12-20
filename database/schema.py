from database.connection import create_connection
from contextlib import closing

def initialize_database():
    with closing(create_connection()) as connection:
        query = """
            CREATE TABLE IF NOT EXISTS movies(
                movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                genre TEXT NOT NULL,
                duration TEXT NOT NULL,
                language TEXT NOT NULL,
                release_date TEXT NOT NULL
            )
        """            

        connection.execute(query)
        connection.commit()