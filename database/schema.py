
from contextlib import closing

from database.connection import create_connection


def initialize_database():
    with closing(create_connection()) as connection:
        

        # 1. Movies
        connection.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                genre TEXT NOT NULL,
                duration INTEGER NOT NULL CHECK (duration > 0),
                language TEXT NOT NULL,
                release_date TEXT NOT NULL,
                description TEXT,
                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1))
            )
        """)

        # 2. Screens
        connection.execute("""
            CREATE TABLE IF NOT EXISTS screens (
                screen_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1))
            )
        """)

        # 3. Ticket categories
        connection.execute("""
            CREATE TABLE IF NOT EXISTS ticket_categories (
                category_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                price_paise INTEGER NOT NULL CHECK (price_paise >= 0),
                description TEXT,
                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1))
            )
        """)

        # 4. Physical seats
        connection.execute("""
            CREATE TABLE IF NOT EXISTS seats (
                seat_id INTEGER PRIMARY KEY AUTOINCREMENT,
                screen_id INTEGER NOT NULL,
                row_label TEXT NOT NULL,
                seat_number INTEGER NOT NULL CHECK (seat_number > 0),
                category_id INTEGER NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1)),

                FOREIGN KEY (screen_id)
                    REFERENCES screens(screen_id),

                FOREIGN KEY (category_id)
                    REFERENCES ticket_categories(category_id),

                UNIQUE (screen_id, row_label, seat_number),
                UNIQUE (screen_id, seat_id)
            )
        """)

        # 5. Showtimes
        connection.execute("""
            CREATE TABLE IF NOT EXISTS showtimes (
                showtime_id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_id INTEGER NOT NULL,
                screen_id INTEGER NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1)),

                FOREIGN KEY (movie_id)
                    REFERENCES movies(movie_id),

                FOREIGN KEY (screen_id)
                    REFERENCES screens(screen_id),

                CHECK (end_time > start_time),

                UNIQUE (showtime_id, screen_id)
            )
        """)

        # 6. Availability of each physical seat for each showtime
        connection.execute("""
            CREATE TABLE IF NOT EXISTS showtime_seats (
                showtime_id INTEGER NOT NULL,
                screen_id INTEGER NOT NULL,
                seat_id INTEGER NOT NULL,

                status TEXT NOT NULL DEFAULT 'AVAILABLE'
                    CHECK (status IN ('AVAILABLE', 'HELD', 'BOOKED')),

                hold_session_id TEXT,
                hold_expires_at TEXT,

                PRIMARY KEY (showtime_id, seat_id),

                FOREIGN KEY (showtime_id, screen_id)
                    REFERENCES showtimes(showtime_id, screen_id),

                FOREIGN KEY (screen_id, seat_id)
                    REFERENCES seats(screen_id, seat_id),

                CHECK (
                    (status = 'HELD'
                        AND hold_session_id IS NOT NULL
                        AND hold_expires_at IS NOT NULL)
                    OR
                    (status != 'HELD'
                        AND hold_session_id IS NULL
                        AND hold_expires_at IS NULL)
                )
            )
        """)

        # 7. Customers
        connection.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT
                    (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
            )
        """)

        # 8. Bookings
        connection.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                showtime_id INTEGER NOT NULL,
                total_amount_paise INTEGER NOT NULL
                    CHECK (total_amount_paise >= 0),

                status TEXT NOT NULL DEFAULT 'CONFIRMED'
                    CHECK (status IN ('CONFIRMED', 'CANCELLED')),

                booking_time TEXT NOT NULL DEFAULT
                    (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),

                FOREIGN KEY (customer_id)
                    REFERENCES customers(customer_id),

                FOREIGN KEY (showtime_id)
                    REFERENCES showtimes(showtime_id),

                UNIQUE (booking_id, showtime_id)
            )
        """)

        # 9. Tickets
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_id INTEGER NOT NULL,
                showtime_id INTEGER NOT NULL,
                seat_id INTEGER NOT NULL,

                price_paise INTEGER NOT NULL CHECK (price_paise >= 0),
                ticket_code TEXT NOT NULL UNIQUE,
                validated_at TEXT,

                FOREIGN KEY (booking_id, showtime_id)
                    REFERENCES bookings(booking_id, showtime_id),

                FOREIGN KEY (showtime_id, seat_id)
                    REFERENCES showtime_seats(showtime_id, seat_id),

                UNIQUE (showtime_id, seat_id)
            )
        """)

        # Useful indexes
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_showtimes_movie
            ON showtimes(movie_id)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_showtimes_screen_time
            ON showtimes(screen_id, start_time, end_time)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_showtime_seats_status
            ON showtime_seats(showtime_id, status)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_bookings_customer
            ON bookings(customer_id)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_bookings_showtime
            ON bookings(showtime_id)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_tickets_booking
            ON tickets(booking_id)
        """)

        connection.commit()


