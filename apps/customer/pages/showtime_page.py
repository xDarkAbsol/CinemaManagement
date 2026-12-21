import tkinter as tk
from datetime import datetime
from managers.showtime_manager import ShowtimeManager


#* Colors

BG = "#0b0b1a"
PANEL = "#2d2456"
ACCENT = "#7c3aed"
TEXT = "#c4b5fd"
WHITE = "#ffffff"


class ShowtimePage(tk.Frame):
    def __init__(self, parent, movie, select_showtime, go_back):
        super().__init__(parent, bg=BG)
        self.movie = movie
        self.select_showtime = select_showtime
        self.go_back = go_back
        self.database = ShowtimeManager()
        self.create_page()
        self.display_dates()


    #* Showtime page
    def create_page(self):
        tk.Button(
            self,
            text="Back to Movies",
            bg=PANEL,
            fg=WHITE,
            relief="flat",
            command=self.go_back
        ).pack(anchor="w", padx=25, pady=(20, 15))
        tk.Label(
            self,
            text=self.movie.title,
            font=("Arial", 22, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(anchor="w", padx=25)
        tk.Label(
            self,
            text="Select a Date",
            font=("Arial", 14, "bold"),
            bg=BG,
            fg=TEXT
        ).pack(anchor="w", padx=25, pady=(20, 10))

        self.date_frame = tk.Frame(self, bg=BG)
        self.date_frame.pack(fill="x", padx=25)
        self.showtime_frame = tk.Frame(self, bg=BG)
        self.showtime_frame.pack(fill="both", expand=True, padx=25, pady=20)


    #* Display available dates
    def display_dates(self):
        dates = self.database.get_movie_showtime_dates(
            self.movie.movie_id
        )

        if not dates:
            tk.Label(
                self.date_frame,
                text="No upcoming showtimes available.",
                bg=BG,
                fg=TEXT
            ).pack(anchor="w")
            return

        for show_date in dates:
            display_date = datetime.strptime(
                show_date, "%Y-%m-%d"
            ).strftime("%d %b %Y")
            tk.Button(
                self.date_frame,
                text=display_date,
                bg=PANEL,
                fg=WHITE,
                relief="flat",
                padx=15,
                pady=10,
                command=lambda d=show_date: self.display_showtimes(d)
            ).pack(side="left", padx=5)


    #* Display showtimes for selected date
    def display_showtimes(self, show_date):
        for widget in self.showtime_frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.showtime_frame,
            text="Available Showtimes",
            font=("Arial", 16, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(anchor="w", pady=(0, 15))
        showtimes = self.database.get_showtimes_by_date(
            self.movie.movie_id,
            show_date
        )

        for showtime in showtimes:
            start_time = datetime.fromisoformat(
                showtime["start_time"]
            ).strftime("%I:%M %p")
            tk.Button(
                self.showtime_frame,
                text=f"{start_time}  |  {showtime['screen_name']}",
                bg=PANEL,
                fg=WHITE,
                relief="flat",
                padx=20,
                pady=12,
                command=lambda s=showtime: self.select_showtime(s)
            ).pack(anchor="w", pady=5)
