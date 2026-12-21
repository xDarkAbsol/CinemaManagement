import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from models.movie import Movie
from managers.movie_manager import MovieManager
from database.schema import initialize_database


# Colors
BG = "#0b0b1a"
SIDEBAR = "#1a1635"
PANEL = "#2d2456"
ACCENT = "#7c3aed"
TEXT = "#c4b5fd"
WHITE = "#ffffff"


class CinemaApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Cinema Management System")
        self.root.geometry("1100x750")
        self.root.minsize(850, 600)
        self.root.configure(bg=BG)

        initialize_database()
        self.database = MovieManager()

        self.create_header()
        self.create_movie_frame()
        self.display_movies()

    #* Header Section 

    def create_header(self):
        self.header = tk.Frame(self.root, bg=BG)
        self.header.pack(fill="x", padx=30, pady=(30, 20))

        title = tk.Label(
            self.header,
            text="Movie Management",
            font=("Arial", 24, "bold"),
            bg=BG,
            fg=WHITE
        )
        title.pack(anchor="w")

        subtitle = tk.Label(
            self.header,
            text="Manage your cinema's movie collection",
            font=("Arial", 11),
            bg=BG,
            fg=TEXT
        )
        subtitle.pack(anchor="w", pady=(5, 0))

    #* Movie Section 

    def create_movie_frame(self):
        self.section = tk.Frame(self.root, bg=BG)
        self.section.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 25)
        )

        #* Toolbar Frame
        toolbar = tk.Frame(self.section, bg=BG)
        toolbar.pack(fill="x", pady=(0, 15))

        #* Search
        self.search_entry = tk.Entry(
            toolbar,
            font=("Arial", 11),
            bg=PANEL,
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat"
        )
        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=10,
            padx=(0, 10)
        )
        self.search_entry.insert(0, "Search movies...")

        self.search_entry.bind(
            "<FocusIn>",
            self.clear_search_placeholder
        )
        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_movies()
        )

        self.create_button(
            toolbar,
            "Search",
            self.search_movies
        ).pack(side="left", padx=5)

        self.create_button(
            toolbar,
            "Refresh",
            self.display_movies
        ).pack(side="left", padx=5)

        self.create_button(
            toolbar,
            "+ Movie",
            self.add_movie
        ).pack(side="left", padx=5)

        # Movie table
        columns = (
            "ID",
            "Title",
            "Genre",
            "Duration",
            "Language",
            "Release Date"
        )

        self.style_table()

        table_frame = tk.Frame(self.section, bg=BG)
        table_frame.pack(fill="both", expand=True)

        self.movie_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        widths = {
            "ID": 50,
            "Title": 220,
            "Genre": 130,
            "Duration": 100,
            "Language": 120,
            "Release Date": 130
        }

        for column in columns:
            self.movie_table.heading(column, text=column)
            self.movie_table.column(
                column,
                anchor="center",
                width=widths[column]
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.movie_table.yview
        )

        self.movie_table.configure(
            yscrollcommand=scrollbar.set
        )

        self.movie_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(side="right", fill="y")

        self.movie_table.bind(
            "<Double-1>",
            lambda event: self.edit_movie()
        )

        #* Bottom action buttons
        action_frame = tk.Frame(self.section, bg=BG)
        action_frame.pack(fill="x", pady=(15, 0))

        self.create_button(
            action_frame,
            "Edit Selected",
            self.edit_movie
        ).pack(side="left", padx=(0, 10))

        self.create_button(
            action_frame,
            "Deactivate Selected",
            self.deactivate_movie
        ).pack(side="left")

    #* Button Function 

    def create_button(self, parent, text, command):
        return tk.Button(
            parent,
            text=text,
            bg=ACCENT,
            fg=WHITE,
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=15,
            pady=9,
            cursor="hand2",
            command=command
        )

    #* Display Movies 

    def display_movies(self):
        movies = self.database.get_all_movies()
        self.populate_table(movies)

    def populate_table(self, movies):

        for item in self.movie_table.get_children():
            self.movie_table.delete(item)

        self.movie_table.tag_configure(
            "even",
            background=PANEL,
            foreground=WHITE
        )

        self.movie_table.tag_configure(
            "odd",
            background=SIDEBAR,
            foreground=WHITE
        )

        for index, movie in enumerate(movies):

            tag = "even" if index % 2 == 0 else "odd"

            self.movie_table.insert(
                "",
                "end",
                values=(
                    movie.movie_id,
                    movie.title,
                    movie.genre,
                    movie.duration,
                    movie.language,
                    movie.release_date
                ),
                tags=(tag,)
            )

    #* Search Movie

    def clear_search_placeholder(self, event):
        if self.search_entry.get() == "Search movies...":
            self.search_entry.delete(0, tk.END)

    def search_movies(self):

        query = self.search_entry.get().strip()

        if not query or query == "Search movies...":
            self.display_movies()
            return

        movies = self.database.search_movies(query)
        self.populate_table(movies)

        if not movies:
            messagebox.showinfo(
                "Search Results",
                "No matching movies found."
            )

    #* Add Movie

    def add_movie(self):
        self.open_movie_form()

    #* Edit Movie 

    def edit_movie(self):

        movie_id = self.get_selected_movie_id()

        if movie_id is None:
            messagebox.showwarning(
                "No Selection",
                "Please select a movie first."
            )
            return

        movie = self.database.get_movie(movie_id)

        if movie is None:
            messagebox.showerror(
                "Error",
                "Movie not found."
            )
            return

        self.open_movie_form(movie)

    #* Movie Form 

    def open_movie_form(self, movie=None):

        is_editing = movie is not None

        window = tk.Toplevel(self.root)
        window.title(
            "Edit Movie" if is_editing else "Add Movie"
        )
        window.configure(bg=BG)
        window.geometry("550x600")
        window.resizable(False, False)
        window.transient(self.root)
        window.grab_set()

        title = tk.Label(
            window,
            text="Edit Movie" if is_editing else "Add New Movie",
            font=("Arial", 20, "bold"),
            bg=BG,
            fg=WHITE
        )
        title.pack(
            anchor="w",
            padx=25,
            pady=(25, 20)
        )

        self.title_entry = self.create_input(window, "Title")
        self.genre_entry = self.create_input(window, "Genre")
        self.duration_entry = self.create_input(window, "Duration (minutes)")
        self.language_entry = self.create_input(window, "Language")
        self.release_date_entry = self.create_input(
            window,
            "Release Date (YYYY-MM-DD)"
        )
        self.description_entry = self.create_input(
            window,
            "Description (optional)"
        )

        #* Fill existing values when editing
        if is_editing:
            self.title_entry.insert(0, movie.title)
            self.genre_entry.insert(0, movie.genre)
            self.duration_entry.insert(0, str(movie.duration))
            self.language_entry.insert(0, movie.language)
            self.release_date_entry.insert(0, movie.release_date)

            if movie.description:
                self.description_entry.insert(0, movie.description)

        save_button = self.create_button(
            window,
            "Update Movie" if is_editing else "Save Movie",
            lambda: self.save_movie(window, movie.movie_id if is_editing else None)
        )

        save_button.pack(pady=25)

    #* Save / Update Movie 

    def save_movie(self, window, movie_id=None):

        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        duration = self.duration_entry.get().strip()
        language = self.language_entry.get().strip()
        release_date = self.release_date_entry.get().strip()
        description = self.description_entry.get().strip()

        #* Validate empty fields
        if not all([
            title,
            genre,
            duration,
            language,
            release_date
        ]):
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all required fields."
            )
            return

        #* Validate duration
        try:
            duration = int(duration)

            if duration <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Duration",
                "Duration must be a positive integer."
            )
            return

        #* Validate date
        try:
            datetime.strptime(release_date, "%Y-%m-%d")

        except ValueError:
            messagebox.showerror(
                "Invalid Date",
                "Please use the format YYYY-MM-DD."
            )
            return

        movie = Movie(
            title=title,
            genre=genre,
            duration=duration,
            language=language,
            release_date=release_date,
            description=description or None
        )

        try:
            if movie_id is None:
                self.database.add_movie(movie)

                messagebox.showinfo(
                    "Success",
                    "Movie added successfully."
                )

            else:
                updated = self.database.update_movie(
                    movie_id,
                    movie
                )

                if not updated:
                    messagebox.showerror(
                        "Error",
                        "Movie could not be updated."
                    )
                    return

                messagebox.showinfo(
                    "Success",
                    "Movie updated successfully."
                )

            self.display_movies()
            window.destroy()

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

    #* Movie Deletion

    def deactivate_movie(self):

        movie_id = self.get_selected_movie_id()

        if movie_id is None:
            messagebox.showwarning(
                "No Selection",
                "Please select a movie first."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Deactivation",
            "Are you sure you want to deactivate this movie?"
        )

        if not confirm:
            return

        try:
            success = self.database.deactivate_movie(movie_id)

            if success:
                self.display_movies()

                messagebox.showinfo(
                    "Success",
                    "Movie deactivated successfully."
                )
            else:
                messagebox.showerror(
                    "Error",
                    "Movie could not be deactivated."
                )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

    #* Get Selected Movie

    def get_selected_movie_id(self):

        selected = self.movie_table.selection()

        if not selected:
            return None

        values = self.movie_table.item(
            selected[0],
            "values"
        )

        return int(values[0])

    #* Input Function

    def create_input(self, parent, label_text):

        label = tk.Label(
            parent,
            text=label_text,
            bg=BG,
            fg=TEXT,
            font=("Arial", 10)
        )

        label.pack(
            anchor="w",
            padx=25,
            pady=(10, 5)
        )

        entry = tk.Entry(
            parent,
            font=("Arial", 11),
            bg=PANEL,
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat"
        )

        entry.pack(
            fill="x",
            padx=25,
            ipady=8,
            ipadx=10
        )

        return entry

    #* Table Styling

    def style_table(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=PANEL,
            foreground=WHITE,
            fieldbackground=PANEL,
            rowheight=40,
            font=("Arial", 11)
        )

        style.configure(
            "Treeview.Heading",
            background=SIDEBAR,
            foreground=TEXT,
            font=("Arial", 11, "bold"),
            relief="flat",
            padding=10
        )

        style.map(
            "Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", WHITE)]
        )


