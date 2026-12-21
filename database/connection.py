import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent.parent / 'cinema.db'

def create_connection():
    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout = 10
    )

    connection.row_factory = sqlite3.Row
    #* Foreign Keys
    connection.execute('PRAGMA foreign_keys = ON')
    return connection