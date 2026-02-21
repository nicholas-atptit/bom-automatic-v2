"""Entry point for the AIO Nexar Auto Pricer application."""

import tkinter as tk
from src.main_gui import PriceApp


def main():
    root = tk.Tk()
    PriceApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
