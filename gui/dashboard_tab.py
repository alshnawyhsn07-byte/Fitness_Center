"""Dashboard tab: the first screen, four wide cards with live numbers."""
import tkinter as tk
from gui import theme
from services.reports import dashboard_stats


class DashboardTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        tk.Label(self, text="Dashboard",
                 font=("Segoe UI", 16, "bold")).pack(pady=(22, 2))
        tk.Label(self, text="Live numbers from the system", fg=theme.SUBTLE).pack()

        stats = dashboard_stats()
        cards = tk.Frame(self)
        cards.pack(fill="x", padx=24, pady=22)
        data = [
            ("Active members", stats["active_members"]),
            ("Check-ins today", stats["visits_today"]),
            ("Revenue this month (EGP)", stats["revenue_month_egp"]),
            ("Expiring in 7 days", stats["expiring_soon"]),
        ]
        for col, (title, value) in enumerate(data):
            cards.grid_columnconfigure(col, weight=1, uniform="cards")
            card = tk.Frame(cards, bg=theme.CARD, padx=14, pady=16,
                            highlightbackground=theme.BORDER, highlightthickness=1)
            card.grid(row=0, column=col, padx=6, sticky="ew")
            strip = tk.Frame(card, bg=theme.ACCENT, height=4)
            strip.pack(fill="x", pady=(0, 12))
            tk.Label(card, text=str(value), bg=theme.CARD, fg=theme.ACCENT,
                     font=("Segoe UI", 26, "bold")).pack()
            tk.Label(card, text=title, bg=theme.CARD, fg=theme.SUBTLE,
                     font=("Segoe UI", 10), wraplength=150,
                     justify="center").pack()
