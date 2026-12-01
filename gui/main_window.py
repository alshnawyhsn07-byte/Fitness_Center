import tkinter as tk
from tkinter import ttk, messagebox
from gui import theme
from gui.login_window import ask_login
from gui.billing_tab import BillingTab
from gui.dashboard_tab import DashboardTab
from services.members import add_member, search_members, set_suspended
from services.reports import (
    revenue_summary,
    revenue_by_package,
    active_members_count,
    attendance_per_day,
)


class MainWindow(tk.Tk):
    def __init__(self, user):
        super().__init__()
        theme.apply_theme(self)
        self.user = user
        self.title("Fitness Center - " + user["username"] + " (" + user["role"] + ")")
        self.geometry("900x620")
        self.build_ui()

    def build_ui(self):
        """Builds (or rebuilds) the whole window with the current colors.

        The toggle button uses this: destroy every widget, then build
        them again so they read the new palette.
        """
        for widget in self.winfo_children():
            widget.destroy()

        header = tk.Frame(self, bg=theme.HEADER,
                          highlightbackground=theme.BORDER, highlightthickness=1)
        header.pack(fill="x")
        tk.Label(header, text="Fitness Center", bg=theme.HEADER, fg=theme.ACCENT,
                 font=("Segoe UI", 15, "bold")).pack(side="left", padx=12, pady=10)

        switch_text = "Dark mode 🌙" if theme.MODE == "light" else "Light mode ☀️"
        tk.Button(header, text=switch_text,
                  command=self.on_toggle_mode).pack(side="right", padx=12)
        tk.Label(header, text=self.user["username"] + " (" + self.user["role"] + ")",
                 bg=theme.HEADER, fg=theme.SUBTLE).pack(side="right", padx=12)

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True)

        self.dashboard_tab = DashboardTab(tabs)
        tabs.add(self.dashboard_tab, text="🏠 Dashboard")

        self.members_tab = tk.Frame(tabs)
        tabs.add(self.members_tab, text="👥 Members")
        self.build_members_tab()

        self.billing_tab = BillingTab(tabs)
        tabs.add(self.billing_tab, text="💳 Billing")

        if self.user["role"] == "manager":
            self.reports_tab = tk.Frame(tabs)
            tabs.add(self.reports_tab, text="📊 Reports")
            self.build_reports_tab()

    def on_toggle_mode(self):
        """Switches between light and dark, then rebuilds the window."""
        theme.set_mode("dark" if theme.MODE == "light" else "light")
        theme.apply_theme(self)
        self.build_ui()

    def build_members_tab(self):
        top = tk.Frame(self.members_tab)
        top.pack(fill="x", padx=10, pady=10)
        self.search_entry = tk.Entry(top, width=30)
        self.search_entry.pack(side="left")
        tk.Button(top, text="Search", command=self.refresh_members).pack(side="left", padx=5)
        self.status_filter = ttk.Combobox(top, values=["All", "Active", "Suspended"], state="readonly", width=10)
        self.status_filter.set("All")
        self.status_filter.pack(side="left")
        self.status_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_members())
        tk.Button(top, text="Suspend / Activate selected", command=self.on_toggle).pack(side="right")

        columns = ("id", "name", "phone", "status")
        self.table = ttk.Treeview(self.members_tab, columns=columns, show="headings", height=10)
        for col in columns:
            self.table.heading(col, text=col.capitalize())
        self.table.column("id", width=50)
        self.table.tag_configure("odd", background=theme.STRIPE)
        self.table.tag_configure("active", foreground=theme.GREEN)      # active member
        self.table.tag_configure("suspended", foreground=theme.AMBER)   # suspended member
        self.table.pack(fill="both", expand=True, padx=10)

        form = tk.Frame(self.members_tab)
        form.pack(fill="x", padx=10, pady=10)
        tk.Label(form, text="Name").pack(side="left")
        self.name_entry = tk.Entry(form, width=20)
        self.name_entry.pack(side="left", padx=5)
        tk.Label(form, text="Phone").pack(side="left")
        self.phone_entry = tk.Entry(form, width=15)
        self.phone_entry.pack(side="left", padx=5)
        tk.Button(form, text="Add member", command=self.on_add).pack(side="left", padx=5)

        self.refresh_members()

    def refresh_members(self):
        for row in self.table.get_children():
            self.table.delete(row)
        status = self.status_filter.get().lower()
        for i, m in enumerate(search_members(self.search_entry.get(), status)):
            status_text = "Suspended" if m["is_suspended"] else "Active"
            tags = ["active" if status_text == "Active" else "suspended"]
            if i % 2:
                tags.append("odd")
            self.table.insert("", "end", values=(m["id"], m["full_name"], m["phone"], status_text),
                              tags=tags)

    def on_add(self):
        try:
            add_member(self.name_entry.get(), self.phone_entry.get())
        except ValueError as e:
            messagebox.showerror("Cannot add", str(e))
            return
        self.name_entry.delete(0, "end")
        self.phone_entry.delete(0, "end")
        self.refresh_members()

    def on_toggle(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo("Select a member", "Click a member in the table first")
            return
        member_id, _, _, status = self.table.item(selected[0])["values"]
        set_suspended(member_id, status == "Active")
        self.refresh_members()

    def build_reports_tab(self):
        summary = revenue_summary()
        cards = tk.Frame(self.reports_tab)
        cards.pack(pady=10)
        data = [
            ("Payments", summary["payments"]),
            ("Total revenue (EGP)", summary["total_egp"]),
            ("Active members", active_members_count()),
        ]
        for col, (title, value) in enumerate(data):
            card = tk.Frame(cards, bg=theme.CARD, padx=18, pady=10,
                            highlightbackground=theme.BORDER, highlightthickness=1)
            card.grid(row=0, column=col, padx=8)
            tk.Label(card, text=str(value), bg=theme.CARD, fg=theme.ACCENT,
                     font=("Segoe UI", 18, "bold")).pack()
            tk.Label(card, text=title, bg=theme.CARD, fg=theme.SUBTLE,
                     font=("Segoe UI", 9)).pack()

        tk.Label(self.reports_tab, text="Revenue by package").pack()
        table = ttk.Treeview(self.reports_tab, columns=("package", "sold", "total_egp"),
                             show="headings", height=3)
        for col, label in (("package", "Package"), ("sold", "Sold"),
                           ("total_egp", "Total (EGP)")):
            table.heading(col, text=label)
        table.tag_configure("odd", background=theme.STRIPE)
        table.pack(fill="x", padx=10, pady=5)
        for i, r in enumerate(revenue_by_package()):
            tag = "odd" if i % 2 else ""
            table.insert("", "end", values=(r["package"], r["sold"], r["total_egp"]),
                         tags=(tag,))

        tk.Label(self.reports_tab, text="Attendance per day - last 14 days").pack(pady=(10, 0))
        days = list(reversed(attendance_per_day()[:14]))
        canvas = tk.Canvas(self.reports_tab, width=840, height=170,
                           bg=theme.CARD, highlightthickness=1,
                           highlightbackground=theme.BORDER)
        canvas.pack(padx=10, pady=5)
        if days:
            top = max(r["visits"] for r in days)
            slot = 820 / len(days)
            for i, r in enumerate(days):
                bar_h = 110 * r["visits"] / top
                x0 = 10 + i * slot + 6
                x1 = 10 + (i + 1) * slot - 6
                canvas.create_rectangle(x0, 140 - bar_h, x1, 140,
                                        fill=theme.ACCENT, outline="")
                canvas.create_text((x0 + x1) / 2, 152, text=r["visit_date"][5:],
                                   fill=theme.SUBTLE, font=("Segoe UI", 8))
                canvas.create_text((x0 + x1) / 2, 130 - bar_h, text=str(r["visits"]),
                                   fill=theme.SUBTLE, font=("Segoe UI", 8))
        else:
            canvas.create_text(420, 85, text="No attendance yet", fill=theme.SUBTLE)


if __name__ == "__main__":
    logged_in = ask_login()
    if logged_in:
        MainWindow(logged_in).mainloop()
