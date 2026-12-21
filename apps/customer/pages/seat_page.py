import tkinter as tk
import uuid
from managers.showtime_seat_manager import ShowtimeSeatManager


#* Colors

BG = "#0b0b1a"
PANEL = "#2d2456"
ACCENT = "#7c3aed"
TEXT = "#c4b5fd"
WHITE = "#ffffff"
GREEN = "#16a34a"
RED = "#dc2626"


class SeatPage(tk.Frame):
    def __init__(self, parent, showtime, go_back):
        super().__init__(parent, bg=BG)
        self.showtime = showtime
        self.go_back = go_back
        self.database = ShowtimeSeatManager()
        self.session_id = str(uuid.uuid4())
        self.selected_seats = []
        self.create_page()
        self.display_seats()
        self.refresh_seats()


    #* Seat page
    def create_page(self):
        tk.Button(
            self,
            text="Back to Showtimes",
            bg=PANEL,
            fg=WHITE,
            relief="flat",
            command=self.go_back
        ).pack(anchor="w", padx=25, pady=(20, 15))
        tk.Label(
            self,
            text="Select Your Seats",
            font=("Arial", 22, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(anchor="w", padx=25)
        self.seat_frame = tk.Frame(self, bg=BG)
        self.seat_frame.pack(fill="both", expand=True, padx=25, pady=20)
        self.total_label = tk.Label(
            self,
            text="Total: ₹0",
            font=("Arial", 16, "bold"),
            bg=BG,
            fg=WHITE
        )
        self.total_label.pack(anchor="e", padx=25, pady=15)


    #* Display seats
    def display_seats(self):
        for widget in self.seat_frame.winfo_children():
            widget.destroy()

        seats = self.database.get_showtime_seats(
            self.showtime["showtime_id"]
        )
        current_rows = {}

        for seat in seats:
            row_label = seat["row_label"]
            if row_label not in current_rows:
                current_rows[row_label] = tk.Frame(
                    self.seat_frame,
                    bg=BG
                )
                current_rows[row_label].pack(pady=5)
                tk.Label(
                    current_rows[row_label],
                    text=row_label,
                    bg=BG,
                    fg=TEXT,
                    width=3
                ).pack(side="left")
            seat_id = seat["seat_id"]
            status = seat["status"]

            if status == "BOOKED":
                seat_color = RED
            elif status == "HELD" and seat["hold_session_id"] != self.session_id:
                seat_color = "#555555"
            elif seat_id in self.selected_seats:
                seat_color = ACCENT
            else:
                seat_color = GREEN
            tk.Button(
                current_rows[row_label],
                text=str(seat["seat_number"]),
                bg=seat_color,
                fg=WHITE,
                width=4,
                relief="flat",
                state=(
                    "disabled"
                    if status == "BOOKED"
                    or (
                        status == "HELD"
                        and seat["hold_session_id"] != self.session_id
                    )
                    else "normal"
                ),
                command=lambda s=seat: self.select_seat(s)
            ).pack(side="left", padx=3)


    #* Select or deselect a seat
    def select_seat(self, seat):
        seat_id = seat["seat_id"]
        if seat_id in self.selected_seats:
            self.database.release_seat(
                self.showtime["showtime_id"],
                seat_id,
                self.session_id
            )

            self.selected_seats.remove(seat_id)

        else:
            success = self.database.hold_seat(
                self.showtime["showtime_id"],
                seat_id,
                self.session_id
            )

            if success:
                self.selected_seats.append(seat_id)
            else:
                tk.messagebox.showwarning(
                    "Seat unavailable",
                    "This seat has already been held by someone else."
                )
        self.display_seats()
        self.update_total()


    #* Calculate total
    def update_total(self):
        seats = self.database.get_showtime_seats(
            self.showtime["showtime_id"]
        )
        total = 0

        for seat in seats:
            if seat["seat_id"] in self.selected_seats:
                total += seat["price_paise"]

        self.total_label.config(
            text=f"Total: ₹{total / 100:.2f}"
        )


    #* Refresh seats automatically
    def refresh_seats(self):
        self.display_seats()
        self.update_total()
        self.after(3000, self.refresh_seats)
