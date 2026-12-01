import tkinter as tk
from tkinter import messagebox
from services.auth import login
from gui import theme


class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        theme.apply_theme(self)
        self.title("Fitness Center - Login")
        self.geometry("340x340")
        self.resizable(False, False)
        self.user = None

        tk.Label(self, text="Fitness Center", bg=theme.BG, fg=theme.ACCENT,
                 font=("Segoe UI", 16, "bold")).pack(pady=(28, 12))

        card = tk.Frame(self, bg=theme.CARD, padx=25, pady=20,
                        highlightbackground=theme.BORDER, highlightthickness=1)
        card.pack()

        tk.Label(card, text="Username", bg=theme.CARD).pack(anchor="w")
        self.username_entry = tk.Entry(card, width=26, bg=theme.STRIPE,
                                       insertbackground=theme.TEXT, relief="flat")
        self.username_entry.pack(pady=(2, 10), ipady=3)

        tk.Label(card, text="Password", bg=theme.CARD).pack(anchor="w")
        self.password_entry = tk.Entry(card, width=26, show="*", bg=theme.STRIPE,
                                       insertbackground=theme.TEXT, relief="flat")
        self.password_entry.pack(pady=(2, 14), ipady=3)

        tk.Button(card, text="Login", width=20, command=self.try_login).pack()
        self.bind("<Return>", lambda event: self.try_login())

    def try_login(self):
        user = login(self.username_entry.get(), self.password_entry.get())
        if user is None:
            messagebox.showerror("Login failed", "Wrong username or password")
            return
        self.user = user
        self.destroy()


def ask_login():
    """Shows the window. Returns the user dict, or None if closed."""
    window = LoginWindow()
    window.mainloop()
    return window.user


if __name__ == "__main__":
    print("Result:", ask_login())
