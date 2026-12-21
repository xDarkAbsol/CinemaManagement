from apps.customer.pages.showtime_page import ShowtimePage
from apps.customer.pages.seat_page import SeatPage
import tkinter as tk
from apps.customer.pages.movie_page import MoviePage


#* Colors

BG = "#0b0b1a"
SIDEBAR = "#1a1635"
PANEL = "#2d2456"
ACCENT = "#7c3aed"
TEXT = "#c4b5fd"
WHITE = "#ffffff"


class CustomerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cinema - Book Tickets")
        self.geometry("1000x650")
        self.configure(bg=BG)
        self.selected_movie = None
        self.selected_showtime = None
        self.create_header()
        self.page_frame = tk.Frame(self, bg=BG)
        self.page_frame.pack(fill="both", expand=True)
        self.show_movie_page()


    #* Header
    def create_header(self):
        header = tk.Frame(self, bg=SIDEBAR, height=80)
        header.pack(fill="x")
        tk.Label(
            header,
            text="CINEMA",
            font=("Arial", 22, "bold"),
            bg=SIDEBAR,
            fg=WHITE
        ).pack(side="left", padx=25, pady=20)
        tk.Label(
            header,
            text="Book your tickets",
            font=("Arial", 12),
            bg=SIDEBAR,
            fg=TEXT
        ).pack(side="right", padx=25)


    #* Show movie page
    def show_movie_page(self):
        for widget in self.page_frame.winfo_children():
            widget.destroy()

        MoviePage(
            self.page_frame,
            self.select_movie
        ).pack(fill="both", expand=True)


    #* Movie selection
    def select_movie(self, movie):
        self.selected_movie = movie
        self.show_showtime_page()

    #* Show showtime page
    def show_showtime_page(self):
        for widget in self.page_frame.winfo_children():
            widget.destroy()

        ShowtimePage(
            self.page_frame,
            self.selected_movie,
            self.select_showtime,
            self.show_movie_page
        ).pack(fill="both", expand=True)


    #* Showtime selection
    def select_showtime(self, showtime):
        self.selected_showtime = showtime
        self.show_seat_page()

    #* Show seat page
    def show_seat_page(self):
        for widget in self.page_frame.winfo_children():
            widget.destroy()

        SeatPage(
            self.page_frame,
            self.selected_showtime,
            self.show_showtime_page
        ).pack(fill="both", expand=True) 