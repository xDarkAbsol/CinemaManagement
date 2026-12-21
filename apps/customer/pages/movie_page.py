import tkinter as tk
from tkinter import ttk
from managers.movie_manager import MovieManager


#* Colors
BG = "#0b0b1a"
PANEL = "#2d2456"
ACCENT = "#7c3aed"
TEXT = "#c4b5fd"
WHITE = "#ffffff"


class MoviePage(tk.Frame):
    def __init__(self, parent, select_movie):
        super().__init__(parent, bg=BG)
        self.database = MovieManager()
        self.select_movie = select_movie
        self.create_movie_frame()
        self.display_movies()


    #* Movie section
    def create_movie_frame(self):
        tk.Label(
            self,
            text="Now Showing",
            font=("Arial", 20, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(anchor="w", padx=25, pady=(20, 15))

        #* Scrollable movie list
        container = tk.Frame(self, bg=BG)
        container.pack(fill="both", expand=True, padx=25, pady=(0, 20))
        canvas = tk.Canvas(
            container,
            bg=BG,
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=canvas.yview
        )
        self.movie_list = tk.Frame(canvas, bg=BG)
        self.movie_list.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )
        self.movie_window = canvas.create_window(
            (0, 0),
            window=self.movie_list,
            anchor="nw"
        )
        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfig(
                self.movie_window,
                width=event.width
            )
        )

        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        #* Mouse wheel scrolling
        canvas.bind_all(
            "<MouseWheel>",
            lambda event: canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )
        )


    #* Display movies
    def display_movies(self):
        for widget in self.movie_list.winfo_children():
            widget.destroy()

        movies = self.database.get_all_movies()

        for movie in movies:
            movie_card = tk.Frame(
                self.movie_list,
                bg=PANEL,
                padx=15,
                pady=12
            )
            tk.Label(
                movie_card,
                text=movie.title,
                font=("Arial", 14, "bold"),
                bg=PANEL,
                fg=WHITE
            ).pack(anchor="w")
            tk.Label(
                movie_card,
                text=f"{movie.genre}  |  {movie.duration} min  |  {movie.language}",
                font=("Arial", 10),
                bg=PANEL,
                fg=TEXT
            ).pack(anchor="w", pady=5)
            tk.Button(
                movie_card,
                text="Select",
                bg=ACCENT,
                fg=WHITE,
                relief="flat",
                command=lambda m=movie: self.select_movie(m)
            ).pack(anchor="e")
            movie_card.pack(fill="x", pady=5)
