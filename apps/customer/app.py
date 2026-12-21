
import tkinter as tk
from tkinter import messagebox

from managers.movie_manager import MovieManager


# Colours
BG = "#0b0b1a"
SIDEBAR = "#1a1635"
PANEL = "#2d2456"
ACCENT = "#7c3aed"
TEXT = "#c4b5fd"
WHITE = "#ffffff"


class CustomerApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Cinema - Movie Booking")
        self.root.geometry("1000x750")
        self.root.configure(bg=BG)

        
        self.database = MovieManager()

        # Selected information
        self.selected_movie = None
        self.selected_showtime = None
        self.selected_seats = []

        self.create_home_page()

    # HOME PAGE
    

    def create_home_page(self):

        self.clear_window()

        title = tk.Label(
            self.root,
            text="CINEMA",
            font=("Arial", 26, "bold"),
            bg=BG,
            fg=WHITE
        )
        title.pack(pady=(25, 5))

        subtitle = tk.Label(
            self.root,
            text="Discover Movies. Book Your Seats.",
            font=("Arial", 12),
            bg=BG,
            fg=TEXT
        )
        subtitle.pack(pady=(0, 25))

        heading = tk.Label(
            self.root,
            text="Now Showing",
            font=("Arial", 18, "bold"),
            bg=BG,
            fg=WHITE
        )
        heading.pack(anchor="w", padx=40, pady=10)

        # Movie list
        movie_frame = tk.Frame(
            self.root,
            bg=BG
        )
        movie_frame.pack(fill="both", expand=True, padx=40)

        movies = self.database.get_movies()

        if not movies:

            tk.Label(
                movie_frame,
                text="No movies available currently.",
                bg=BG,
                fg=TEXT,
                font=("Arial", 13)
            ).pack(pady=30)

        for movie in movies:

            card = tk.Frame(
                movie_frame,
                bg=PANEL,
                padx=20,
                pady=15
            )
            card.pack(fill="x", pady=8)

            tk.Label(
                card,
                text=movie.title,
                font=("Arial", 16, "bold"),
                bg=PANEL,
                fg=WHITE
            ).pack(anchor="w")

            tk.Label(
                card,
                text=f"{movie.genre} | {movie.duration} mins | {movie.language}",
                bg=PANEL,
                fg=TEXT
            ).pack(anchor="w", pady=5)

            tk.Button(
                card,
                text="View Details",
                bg=ACCENT,
                fg=WHITE,
                relief="flat",
                command=lambda m=movie: self.show_movie_details(m)
            ).pack(anchor="e", pady=5)


    
    # MOVIE DETAILS
    

    def show_movie_details(self, movie):

        self.selected_movie = movie

        self.clear_window()

        self.create_heading("Movie Details")

        tk.Label(
            self.root,
            text=movie.title,
            font=("Arial", 24, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(pady=20)

        details = (
            f"Genre: {movie.genre}\n"
            f"Duration: {movie.duration} minutes\n"
            f"Language: {movie.language}\n"
            f"Release Date: {movie.release_date}"
        )

        tk.Label(
            self.root,
            text=details,
            font=("Arial", 13),
            bg=BG,
            fg=TEXT,
            justify="left"
        ).pack(pady=15)

        tk.Button(
            self.root,
            text="Select Showtime",
            bg=ACCENT,
            fg=WHITE,
            relief="flat",
            padx=20,
            pady=10,
            command=self.show_showtimes
        ).pack(pady=25)

        self.create_back_button(self.create_home_page)


    
    # SHOWTIME SELECTION
    
    def show_showtimes(self):

        self.clear_window()

        self.create_heading("Select Showtime")

        # Temporary sample showtimes
        showtimes = ["10:00 AM", "01:00 PM", "04:00 PM", "07:00 PM"]

        for time in showtimes:

            tk.Button(
                self.root,
                text=time,
                bg=PANEL,
                fg=WHITE,
                font=("Arial", 13),
                relief="flat",
                width=20,
                pady=10,
                command=lambda t=time: self.select_showtime(t)
            ).pack(pady=8)

        self.create_back_button(
            lambda: self.show_movie_details(self.selected_movie)
        )


    def select_showtime(self, time):

        self.selected_showtime = time

        self.selected_seats = []

        self.show_seat_layout()


    
    # SEAT SELECTION
   
    def show_seat_layout(self):

        self.clear_window()

        self.create_heading("Select Your Seats")

        screen_label = tk.Label(
            self.root,
            text="SCREEN",
            bg=PANEL,
            fg=WHITE,
            font=("Arial", 13, "bold"),
            pady=10
        )
        screen_label.pack(fill="x", padx=100, pady=20)

        seat_frame = tk.Frame(
            self.root,
            bg=BG
        )
        seat_frame.pack(pady=15)
        self.seat_buttons = {}

        # Temporary seat layout: 5 rows x 8 seats
        for row in range(5):

            row_label = chr(65 + row)

            for col in range(8):

                seat_number = f"{row_label}{col + 1}"

                seat_button = tk.Button(
                    seat_frame,
                    text=seat_number,
                    width=5,
                    bg=PANEL,
                    fg=WHITE,
                    relief="flat",
                    command=lambda s=seat_number:
                        self.toggle_seat(s)
                )

                seat_button.grid(
                    row=row,
                    column=col,
                    padx=5,
                    pady=5
                )

                self.seat_buttons[seat_number] = seat_button
                seat_button.seat_number = seat_number

        self.seat_frame = seat_frame

        self.price_per_seat = 150

        self.seat_info = tk.Label(
            self.root,
            text="Selected Seats: None",
            bg=BG,
            fg=TEXT,
            font=("Arial", 12)
        )
        self.seat_info.pack(pady=10)

        self.total_label = tk.Label(
            self.root,
            text="Total: ₹0",
            bg=BG,
            fg=WHITE,
            font=("Arial", 14, "bold")
        )
        self.total_label.pack(pady=5)

        tk.Button(
            self.root,
            text="Continue",
            bg=ACCENT,
            fg=WHITE,
            relief="flat",
            padx=25,
            pady=10,
            command=self.show_checkout
        ).pack(pady=15)

        self.create_back_button(self.show_showtimes)


    def toggle_seat(self, seat):

        if seat in self.selected_seats:

            self.selected_seats.remove(seat)

        else:

            self.selected_seats.append(seat)

        self.update_seat_display()


    def update_seat_display(self):

        for seat, button in self.seat_buttons.items():

            if seat in self.selected_seats:
                button.configure(bg=ACCENT)
            else:
                button.configure(bg=PANEL)

        seats = ", ".join(self.selected_seats)

        if not seats:
            seats = "None"

        self.seat_info.config(
            text=f"Selected Seats: {seats}"
        )

        total = len(self.selected_seats) * self.price_per_seat

        self.total_label.config(
            text=f"Total: ₹{total}"
        )


    
    # CHECKOUT
    

    def show_checkout(self):

        if not self.selected_seats:

            messagebox.showwarning(
                "No Seats Selected",
                "Please select at least one seat."
            )
            return

        self.clear_window()

        self.create_heading("Customer Details")

        tk.Label(
            self.root,
            text="Name",
            bg=BG,
            fg=TEXT
        ).pack(pady=(20, 5))

        self.name_entry = tk.Entry(
            self.root,
            font=("Arial", 12),
            width=30
        )
        self.name_entry.pack(ipady=6)

        tk.Label(
            self.root,
            text="Phone Number",
            bg=BG,
            fg=TEXT
        ).pack(pady=(15, 5))

        self.phone_entry = tk.Entry(
            self.root,
            font=("Arial", 12),
            width=30
        )
        self.phone_entry.pack(ipady=6)

        tk.Button(
            self.root,
            text="Confirm Booking",
            bg=ACCENT,
            fg=WHITE,
            relief="flat",
            padx=25,
            pady=10,
            command=self.submit_booking
        ).pack(pady=30)

        self.create_back_button(self.show_seat_layout)


    def submit_booking(self):

        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()

        if not name or not phone:

            messagebox.showwarning(
                "Missing Details",
                "Please enter your name and phone number."
            )
            return

        self.show_confirmation(name, phone)


    
    # BOOKING CONFIRMATION
    

    def show_confirmation(self, name, phone):

        self.clear_window()

        self.create_heading("Booking Confirmation")

        total = len(self.selected_seats) * self.price_per_seat

        details = (
            "Booking Details\n\n"
            f"Movie: {self.selected_movie.title}\n"
            f"Showtime: {self.selected_showtime}\n"
            f"Seats: {', '.join(self.selected_seats)}\n"
            f"Customer: {name}\n"
            f"Phone: {phone}\n\n"
            f"Total Amount: ₹{total}\n\n"
            "Thank you for booking with us!"
        )

        tk.Label(
            self.root,
            text=details,
            font=("Arial", 13),
            bg=BG,
            fg=WHITE,
            justify="left"
        ).pack(pady=35)

        tk.Button(
            self.root,
            text="Back to Home",
            bg=ACCENT,
            fg=WHITE,
            relief="flat",
            padx=25,
            pady=10,
            command=self.create_home_page
        ).pack(pady=15)


    
    # COMMON FUNCTIONS
    

    def create_heading(self, heading):

        tk.Label(
            self.root,
            text=heading,
            font=("Arial", 22, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(pady=25)


    def create_back_button(self, function):

        tk.Button(
            self.root,
            text="← Back",
            bg=SIDEBAR,
            fg=WHITE,
            relief="flat",
            command=function
        ).pack(pady=15)


    def clear_window(self):

        for widget in self.root.winfo_children():

            widget.destroy()
