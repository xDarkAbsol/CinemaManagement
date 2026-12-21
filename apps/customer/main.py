import tkinter as tk
from apps.customer.app import CustomerApp

def main():
    root = tk.Tk()
    app = CustomerApp(root)
    root.mainloop()
if __name__ == "__main__":
    main()