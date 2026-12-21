
from contextlib import closing
from datetime import date, datetime, time, timedelta

from database.connection import create_connection
from database.schema import initialize_database


#* Sample screens

screens = [
    "Screen 1",
    "Screen 2",
    "Screen 3"
]


#* Ticket categories

categories = [
    ("Regular", 15000, "Standard seating"),
    ("Premium", 22000, "Premium seating"),
    ("Recliner", 35000, "Recliner seating")
]


#* Sample customers

customers = [
    ("Rahul Sharma", "rahul@gmail.com", "9876543210"),
    ("Priya Patel", "priya@gmail.com", "9876543211"),
    ("Arjun Mehta", "arjun@gmail.com", "9876543212"),
    ("Ananya Singh", "ananya@gmail.com", "9876543213"),
    ("Rohan Verma", "rohan@gmail.com", "9876543214"),
    ("Sneha Iyer", "sneha@gmail.com", "9876543215"),
    ("Karan Shah", "karan@gmail.com", "9876543216"),
    ("Neha Joshi", "neha@gmail.com", "9876543217"),
    ("Aarav Gupta", "aarav@gmail.com", "9876543218"),
    ("Isha Nair", "isha@gmail.com", "9876543219")
]


#* Insert screens

def seed_screens(connection):
    for screen in screens:
        connection.execute("""
            INSERT OR IGNORE INTO screens (name)
            VALUES (?)
        """, (screen,))


#* Insert ticket categories

def seed_categories(connection):
    for category in categories:
        connection.execute("""
            INSERT OR IGNORE INTO ticket_categories
            (name, price_paise, description)
            VALUES (?, ?, ?)
        """, category)


#* Insert seats for each screen

def seed_seats(connection):
    screen_rows = connection.execute("""
        SELECT screen_id
        FROM screens
        ORDER BY screen_id
    """).fetchall()

    category_rows = connection.execute("""
        SELECT category_id, name
        FROM ticket_categories
    """).fetchall()

    category_ids = {
        row["name"]: row["category_id"]
        for row in category_rows
    }

    for screen in screen_rows:
        for row_label in ["A", "B", "C", "D", "E"]:
            if row_label in ["A", "B"]:
                category_id = category_ids["Regular"]

            elif row_label in ["C", "D"]:
                category_id = category_ids["Premium"]

            else:
                category_id = category_ids["Recliner"]

            for seat_number in range(1, 9):
                connection.execute("""
                    INSERT OR IGNORE INTO seats
                    (screen_id, row_label, seat_number, category_id)
                    VALUES (?, ?, ?, ?)
                """, (
                    screen["screen_id"],
                    row_label,
                    seat_number,
                    category_id
                ))


#* Insert showtimes

def seed_showtimes(connection):
    movies = connection.execute("""
        SELECT movie_id, duration
        FROM movies
        WHERE is_active = 1
        ORDER BY movie_id
    """).fetchall()

    if not movies:
        print("No movies found. Seed the movies table first.")
        return []

    screens = connection.execute("""
        SELECT screen_id
        FROM screens
        WHERE is_active = 1
        ORDER BY screen_id
    """).fetchall()
    showtimes = []
    movie_index = 0

    for day in range(1, 4):
        show_date = date.today() + timedelta(days=day)

        for screen in screens:
            for show_time in [time(10, 0), time(15, 0)]:
                movie = movies[movie_index % len(movies)]
                start = datetime.combine(show_date, show_time)
                end = start + timedelta(
                    minutes=movie["duration"]
                )

                start_time = start.isoformat(timespec="seconds")
                end_time = end.isoformat(timespec="seconds")
                existing = connection.execute("""
                    SELECT showtime_id
                    FROM showtimes
                    WHERE screen_id = ?
                    AND start_time = ?
                """, (
                    screen["screen_id"],
                    start_time
                )).fetchone()

                if existing:
                    showtime_id = existing["showtime_id"]

                else:
                    cursor = connection.execute("""
                        INSERT INTO showtimes
                        (movie_id, screen_id, start_time, end_time)
                        VALUES (?, ?, ?, ?)
                    """, (
                        movie["movie_id"],
                        screen["screen_id"],
                        start_time,
                        end_time
                    ))
                    showtime_id = cursor.lastrowid
                showtimes.append(showtime_id)
                movie_index += 1
    return showtimes


#* Create seat availability for every showtime

def seed_showtime_seats(connection):
    showtimes = connection.execute("""
        SELECT showtime_id, screen_id
        FROM showtimes
        ORDER BY showtime_id
    """).fetchall()

    for showtime in showtimes:
        seats = connection.execute("""
            SELECT seat_id
            FROM seats
            WHERE screen_id = ?
            AND is_active = 1
        """, (showtime["screen_id"],)).fetchall()
        for seat in seats:
            connection.execute("""
                INSERT OR IGNORE INTO showtime_seats
                (showtime_id, screen_id, seat_id)
                VALUES (?, ?, ?)
            """, (
                showtime["showtime_id"],
                showtime["screen_id"],
                seat["seat_id"]
            ))


#* Insert customers

def seed_customers(connection):
    for customer in customers:
        connection.execute("""
            INSERT OR IGNORE INTO customers
            (name, email, phone)
            VALUES (?, ?, ?)
        """, customer)


#* Insert sample bookings and tickets

def seed_bookings(connection):
    customer_rows = connection.execute("""
        SELECT customer_id, email
        FROM customers
        ORDER BY customer_id
    """).fetchall()
    customer_ids = {
        row["email"]: row["customer_id"]
        for row in customer_rows
    }

    showtimes = connection.execute("""
        SELECT showtime_id
        FROM showtimes
        ORDER BY showtime_id
        LIMIT 3
    """).fetchall()

    demo_bookings = [
        ("rahul@gmail.com", 0, "A", [1, 2], "DEMO-BOOKING-001"),
        ("priya@gmail.com", 1, "C", [1, 2], "DEMO-BOOKING-002"),
        ("arjun@gmail.com", 2, "E", [1, 2], "DEMO-BOOKING-003")
    ]

    for email, showtime_index, row_label, seat_numbers, booking_code in demo_bookings:
        if showtime_index >= len(showtimes):
            continue

        showtime_id = showtimes[showtime_index]["showtime_id"]
        #* Check if this demo booking already exists

        existing = connection.execute("""
            SELECT ticket_id
            FROM tickets
            WHERE ticket_code LIKE ?
        """, (booking_code + "-%",)).fetchone()

        if existing:
            continue
        customer_id = customer_ids[email]
        selected_seats = connection.execute("""
            SELECT
                seats.seat_id,
                ticket_categories.price_paise
            FROM seats
            JOIN ticket_categories
                ON seats.category_id = ticket_categories.category_id
            JOIN showtime_seats
                ON seats.seat_id = showtime_seats.seat_id
            WHERE showtime_seats.showtime_id = ?
            AND seats.row_label = ?
            AND seats.seat_number IN (?, ?)
            AND showtime_seats.status = 'AVAILABLE'
        """, (
            showtime_id,
            row_label,
            seat_numbers[0],
            seat_numbers[1]
        )).fetchall()
        if len(selected_seats) != 2:
            continue

        total_amount = sum(
            seat["price_paise"]
            for seat in selected_seats
        )

        cursor = connection.execute("""
            INSERT INTO bookings
            (customer_id, showtime_id, total_amount_paise)
            VALUES (?, ?, ?)
        """, (
            customer_id,
            showtime_id,
            total_amount
        ))
        booking_id = cursor.lastrowid

        for seat in selected_seats:
            ticket_code = (
                f"{booking_code}-{seat['seat_id']}"
            )

            connection.execute("""
                INSERT INTO tickets
                (booking_id, showtime_id, seat_id,
                 price_paise, ticket_code)
                VALUES (?, ?, ?, ?, ?)
            """, (
                booking_id,
                showtime_id,
                seat["seat_id"],
                seat["price_paise"],
                ticket_code
            ))

            connection.execute("""
                UPDATE showtime_seats
                SET status = 'BOOKED'
                WHERE showtime_id = ?
                AND seat_id = ?
            """, (
                showtime_id,
                seat["seat_id"]
            ))


#* Main seed function

def seed_database():
    initialize_database()

    with closing(create_connection()) as connection:
        seed_screens(connection)
        seed_categories(connection)
        seed_seats(connection)
        showtimes = seed_showtimes(connection)
        if not showtimes:
            return

        seed_showtime_seats(connection)
        seed_customers(connection)
        seed_bookings(connection)
        connection.commit()
    print("Dummy data inserted successfully!")


if __name__ == "__main__":
    seed_database()
