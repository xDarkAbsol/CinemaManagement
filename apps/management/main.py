from apps.management.app import CinemaApp
import tkinter as tk

def main():
    root = tk.Tk()
    app = CinemaApp(root)
    root.mainloop()

if __name__ == '__main__':
    main()