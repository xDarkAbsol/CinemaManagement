import tkinter as tk
from tkinter import ttk, messagebox
from models.movie import Movie
from managers.movie_manager import MovieManager
from database.schema import initialize_database

#* Colors

BG = "#0b0b1a"
SIDEBAR = "#1a1635"
PANEL = "#2d2456"
ACCENT = "#7c3aed"
TEXT = "#c4b5fd"
WHITE = "#ffffff"

#* Application

class CinemaApp:
    def __init__(self,root):
        self.root = root
        self.root.title('Cinema Management System')
        self.root.geometry('1000x900')
        self.root.configure(bg=BG)

        self.database = MovieManager()

        self.create_header()
        self.create_movie_frame()
        self.display_movies()

    def create_header(self):
        #* Header Layout
        self.header = tk.Frame(
            self.root,
            bg = BG
        )
        self.header.pack(
            fill = 'x',
            padx = 30,
            pady = (30,10)
        )

        title = tk.Label(
            self.header,
            text = 'Movie Management',
            font = ('Arial',24,'bold'),
            bg = BG,
            fg = WHITE
        )
        title.pack(
            anchor = 'w'
        )

        subtitle = tk.Label(
            self.header,
            text = 'Manage your Cinema\'s Movie Collection',
            font = ('Arial',11,),
            bg = BG,
            fg= TEXT
        )
        subtitle.pack(
            anchor ='w',
            pady = (5,0)
        )

    #* Movie Section
    def create_movie_frame(self):
        self.section = tk.Frame(
            self.root,
            bg = BG
        )
        self.section.pack(
            fill = 'both',
            expand = True,
            padx = 30,
            pady = (0,20)
        )

        add_button = tk.Button(
            self.section,
            text = '+ Movie',
            bg = ACCENT,
            fg = WHITE,
            font = ('Arial',11,'bold'),
            relief = 'flat',
            padx = 20,
            pady = 10,
            command = self.add_movie
        )
        add_button.pack(
            anchor= 'e',
            padx = (0,20),
            pady = (0,15)
        )

        #* Movie Table
        columns = (
            'ID',
            'Title',
            'Genre',
            'Duration',
            'Language',
            'Release Date'
        )

        self.style_table()
        self.movie_table = ttk.Treeview(
            self.section,
            columns = columns,
            show= 'headings'
        )

        for column in columns:
            self.movie_table.heading(
                column,
                text = column
            )

            self.movie_table.column(
                column,
                anchor = 'center',
                width = 140
            )

        self.movie_table.pack(
            expand = True,
            fill = 'both'
        )

    #* Display Movies
    def display_movies(self):
        # Remove Existing Entries
        for item in self.movie_table.get_children():
            self.movie_table.delete(item)

        movies = self.database.get_movies()

        self.movie_table.tag_configure(
            'even',
            background = PANEL,
            foreground = WHITE
        )
        self.movie_table.tag_configure(
            'odd',
            background = SIDEBAR,
            foreground = WHITE
        )

        for index, movie in enumerate(movies):
            tag = 'even' if index % 2 == 0 else 'odd'

            self.movie_table.insert(
                '',
                'end',
                values = (
                    movie.movie_id,
                    movie.title,
                    movie.genre,
                    movie.duration,
                    movie.language,
                    movie.release_date
                ),
                tags = (tag,)
            )

    def add_movie(self):
        self.add_window = tk.Toplevel(self.root)
        self.add_window.title('Add Movie')
        self.add_window.configure(bg = BG)
        self.add_window.geometry('550x600')
        self.add_window.transient(self.root)


        #* Layout
        title = tk.Label(
            self.add_window,
            text = 'Add New Movie',
            font = ('Arial',20,'bold'),
            bg = BG,
            fg = WHITE
        )
        title.pack(
            anchor= 'w',
            padx= 25,
            pady = (25,20)
        )

        #* Entry Boxes
        self.title_entry = self.create_input(
            self.add_window,
            'Title'
        )
        self.genre_entry = self.create_input(
            self.add_window,
            'Genre'
        )
        self.duration_entry = self.create_input(
            self.add_window,
            'Duration'
        )
        self.language_entry = self.create_input(
            self.add_window,
            'Language'
        )
        self.release_date_entry = self.create_input(
            self.add_window,
            'Release Date (YYYY-MM-DD)'
        )

        #* Save Button
        save_button = tk.Button(
            self.add_window,
            text = 'Save Movie',
            bg = ACCENT,
            fg = WHITE,
            font = ('Arial',11,'bold'),
            relief= 'flat',
            padx = 20,
            pady = 10,
            command = self.save_movie
        )
        save_button.pack(
            pady = 25
        )


    def save_movie(self):
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        duration = self.duration_entry.get().strip()
        language = self.language_entry.get().strip()
        release_date = self.release_date_entry.get().strip()

        if not all([title,genre,duration,language,release_date]):
            tk.messagebox.showwarning(
                'Missing Information',
                'Please fill in all the fields'
            )
            return

        try:
            duration = int(duration)

            if duration <= 0:
                raise ValueError

        except ValueError:
            tk.messagebox.showerror(
                'Invalid Duration',
                'Duration must be a positive Integer'
            )
            return

        from datetime import datetime
        try:
            datetime.strptime(release_date,'%Y-%m-%d')
        except ValueError:
            tk.messagebox.showerror(
                'Invalid Date',
                'Format: YYYY-MM-DD'
            )
            return 

        movie = Movie(
            movie_id = None,
            title= title,
            genre=genre,
            duration= duration,
            language= language,
            release_date= release_date
        )

        self.database.add_movie(movie)
        self.display_movies()
        self.add_window.destroy()

    def create_input(self,parent,label):
        label = tk.Label(
            parent,
            text = label,
            bg = BG,
            fg= TEXT,
            font = ('Arial',10)
        )
        label.pack(
            anchor='w',
            padx = 25,
            pady = (10,5)
        )

        entry = tk.Entry(
            parent,
            font = ('Arial',11),
            bg = PANEL,
            fg = WHITE,
            insertbackground= WHITE,
            relief = 'flat'
        )
        entry.pack(
            fill = 'x',
            padx = 25,
            ipady= 8,
            ipadx= 10
        )

        return entry
    
    def style_table(self):
        style = ttk.Style()
        style.theme_use('clam')

        #* Table Body
        style.configure(
            'Treeview',
            background = PANEL,
            foreground = WHITE,
            fieldbackground = PANEL,
            rowheight = 40,
            font = ('Arial',11)
        )

        #* Table Headings
        style.configure(
            'Treeview.Heading',
            background = SIDEBAR,
            foreground = TEXT,
            font = ('Arial',11,'bold'),
            relief = 'flat',
            padding = 10
        )



if __name__ == '__main__':
    root = tk.Tk()
    app = CinemaApp(root)
    app.root.mainloop()