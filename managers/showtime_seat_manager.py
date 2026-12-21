from contextlib import closing
from datetime import datetime, timedelta, timezone
from database.connection import create_connection


class ShowtimeSeatManager:
    #* Get seats for a showtime

    def get_showtime_seats(self, showtime_id):
        current_time = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with closing(create_connection()) as connection:

            #* Release expired holds
            connection.execute("""
                UPDATE showtime_seats
                SET status = 'AVAILABLE',
                    hold_session_id = NULL,
                    hold_expires_at = NULL
                WHERE showtime_id = ?
                AND status = 'HELD'
                AND hold_expires_at <= ?
            """, (showtime_id, current_time))
            connection.commit()
            seats = connection.execute("""
                SELECT
                    seats.seat_id,
                    seats.row_label,
                    seats.seat_number,
                    ticket_categories.name AS category_name,
                    ticket_categories.price_paise,
                    showtime_seats.status,
                    showtime_seats.hold_session_id,
                    showtime_seats.hold_expires_at
                FROM showtime_seats
                JOIN seats
                    ON showtime_seats.seat_id = seats.seat_id
                JOIN ticket_categories
                    ON seats.category_id = ticket_categories.category_id
                WHERE showtime_seats.showtime_id = ?
                ORDER BY seats.row_label, seats.seat_number
            """, (showtime_id,)).fetchall()
            return seats


    #* Hold a seat
    def hold_seat(self, showtime_id, seat_id, session_id):
        current_time = datetime.now(timezone.utc)
        expiry_time = (
            current_time + timedelta(minutes=5)
        ).isoformat(timespec="seconds")
        current_time = current_time.isoformat(timespec="seconds")

        with closing(create_connection()) as connection:
            connection.execute("BEGIN IMMEDIATE")

            #* Release this seat if its previous hold expired
            connection.execute("""
                UPDATE showtime_seats
                SET status = 'AVAILABLE',
                    hold_session_id = NULL,
                    hold_expires_at = NULL
                WHERE showtime_id = ?
                AND seat_id = ?
                AND status = 'HELD'
                AND hold_expires_at <= ?
            """, (showtime_id, seat_id, current_time))

            #* Only hold an available seat or renew our own hold
            result = connection.execute("""
                UPDATE showtime_seats
                SET status = 'HELD',
                    hold_session_id = ?,
                    hold_expires_at = ?
                WHERE showtime_id = ?
                AND seat_id = ?
                AND (
                    status = 'AVAILABLE'
                    OR (
                        status = 'HELD'
                        AND hold_session_id = ?
                    )
                )
            """, (
                session_id,
                expiry_time,
                showtime_id,
                seat_id,
                session_id
            ))
            connection.commit()
            return result.rowcount == 1


    #* Release a seat
    def release_seat(self, showtime_id, seat_id, session_id):
        with closing(create_connection()) as connection:
            connection.execute("""
                UPDATE showtime_seats
                SET status = 'AVAILABLE',
                    hold_session_id = NULL,
                    hold_expires_at = NULL
                WHERE showtime_id = ?
                AND seat_id = ?
                AND status = 'HELD'
                AND hold_session_id = ?
            """, (showtime_id, seat_id, session_id))
            connection.commit()


    #* Extend our active holds
    def extend_holds(self, showtime_id, session_id):
        expiry_time = (
            datetime.now(timezone.utc) + timedelta(minutes=5)
        ).isoformat(timespec="seconds")

        with closing(create_connection()) as connection:
            connection.execute("""
                UPDATE showtime_seats
                SET hold_expires_at = ?
                WHERE showtime_id = ?
                AND status = 'HELD'
                AND hold_session_id = ?
            """, (expiry_time, showtime_id, session_id))
            connection.commit()
