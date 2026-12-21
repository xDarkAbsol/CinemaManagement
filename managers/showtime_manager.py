from contextlib import closing
from datetime import datetime
from database.connection import create_connection

class ShowtimeManager:
    #* Get showtimes for a movie
    def get_movie_showtimes(self, movie_id):
        with closing(create_connection()) as connection:
            showtimes = connection.execute("""
                SELECT
                    showtimes.showtime_id,
                    showtimes.movie_id,
                    showtimes.screen_id,
                    screens.name AS screen_name,
                    showtimes.start_time,
                    showtimes.end_time
                FROM showtimes
                JOIN screens
                    ON showtimes.screen_id = screens.screen_id
                WHERE showtimes.movie_id = ?
                AND showtimes.is_active = 1
                AND screens.is_active = 1
                AND showtimes.start_time >= ?
                ORDER BY showtimes.start_time
            """, (
                movie_id,
                datetime.now().isoformat(timespec="seconds")
                )
            ).fetchall()
            return showtimes


    #* Get available dates for a movie
    def get_movie_showtime_dates(self, movie_id):
        showtimes = self.get_movie_showtimes(movie_id)
        dates = []

        for showtime in showtimes:
            show_date = showtime["start_time"][:10]
            if show_date not in dates:
                dates.append(show_date)
        return dates


    #* Get showtimes for a selected date
    def get_showtimes_by_date(self, movie_id, show_date):
        showtimes = self.get_movie_showtimes(movie_id)
        return [
            showtime
            for showtime in showtimes
            if showtime["start_time"][:10] == show_date
        ]
