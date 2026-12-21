
from datetime import datetime, date, time, timedelta
from models.showtime import Showtime

#connect this with the database connection and implement the CRUD operations for showtimes.
class ShowtimeManager:

    def __init__(self):

        self.showtimes = []
        self.next_id = 1

     # 1. Check screen availability
    def check_screen_availability(
        self, screen_id, start_time, end_time,
        exclude_showtime_id=None
    ):

        for show in self.showtimes:

            if show.showtime_id == exclude_showtime_id:
                continue

            if show.screen_id == screen_id:

                if (start_time < show.end_time and
                        end_time > show.start_time):

                    return False

        return True

    # 2. Add showtime
    def add_showtime(
        self, movie_id, screen_id,
        start_time, movie_duration, ticket_price
    ):

        end_time = start_time + timedelta(
            minutes=movie_duration
        )

        if start_time <= datetime.now():
            print("Cannot schedule a show in the past.")
            return None

        if movie_duration <= 0 or ticket_price < 0:
            print("Invalid duration or ticket price.")
            return None

        available = self.check_screen_availability(
            screen_id, start_time, end_time
        )

        if not available:
            print("Screen is already occupied during this time.")
            return None

        show = Showtime(
            movie_id=movie_id,
            screen_id=screen_id,
            start_time=start_time.isoformat(),
            end_time=end_time.isoformat()
        )

        self.showtimes.append(show)
        self.next_id += 1

        print("Showtime added successfully!")
        return show

    # 3. Get all showtimes
    def get_showtimes(self):
        return sorted(
            self.showtimes,
            key=lambda show: show.start_time
        )

    # 4. Get showtime by ID
    def get_showtime_by_id(self, showtime_id):

        for show in self.showtimes:
            if show.showtime_id == showtime_id:
                return show

        return None

    # 5. Get showtimes by movie
    def get_showtimes_by_movie(self, movie_id):

        return [
            show for show in self.showtimes
            if show.movie_id == movie_id
        ]

    # 6. Get showtimes by date
    def get_showtimes_by_date(self, search_date):

        return [
            show for show in self.showtimes
            if show.start_time.date() == search_date
        ]

    # 7. Update showtime
    def update_showtime(
        self, showtime_id, movie_id,
        screen_id, start_time,
        movie_duration, ticket_price
    ):

        show = self.get_showtime_by_id(showtime_id)

        if show is None:
            print("Showtime not found.")
            return False

        end_time = start_time + timedelta(
            minutes=movie_duration
        )

        if start_time <= datetime.now():
            print("Cannot schedule a show in the past.")
            return False

        if movie_duration <= 0 or ticket_price < 0:
            print("Invalid duration or price.")
            return False

        if not self.check_screen_availability(
            screen_id, start_time, end_time,
            exclude_showtime_id=showtime_id
        ):
            print("Scheduling conflict detected!")
            return False

        show.movie_id = movie_id
        show.screen_id = screen_id
        show.start_time = start_time
        show.end_time = end_time
        show.ticket_price = ticket_price

        print("Showtime updated successfully!")
        return True

    # 8. Delete showtime
    def delete_showtime(self, showtime_id):

        show = self.get_showtime_by_id(showtime_id)

        if show is None:
            print("Showtime not found.")
            return False

        self.showtimes.remove(show)

        print("Showtime deleted successfully!")
        return True