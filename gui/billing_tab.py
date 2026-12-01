import tkinter as tk
from tkinter import ttk, messagebox
from services.subscriptions import (
    list_packages,
    subscribe,
    active_subscription,
    list_subscriptions,
)
from services.members import search_members
from services.billing import pay_subscription, check_in
from gui import theme


class BillingTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        body = tk.Frame(self)
        body.pack(fill="both", expand=True, padx=15, pady=15)

        card = tk.Frame(body, bg=theme.CARD, padx=20, pady=15,
                        highlightbackground=theme.BORDER, highlightthickness=1)
        card.pack(side="left", fill="y", padx=(0, 15))

        tk.Label(card, text="Member billing", bg=theme.CARD,
                 font=("Segoe UI", 12, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 10))

        tk.Label(card, text="Member", bg=theme.CARD).grid(row=1, column=0, padx=10, sticky="e")
        self.member_box = ttk.Combobox(card, state="readonly", width=24)
        self.member_box.grid(row=1, column=1, sticky="w")
        self.refresh_member_list()

        tk.Label(card, text="Package", bg=theme.CARD).grid(row=2, column=0, padx=10, pady=5, sticky="e")
        self.packages = list_packages()
        names = [p["name"] + " - " + str(p["price_piastres"] / 100) + " EGP" for p in self.packages]
        self.package_box = ttk.Combobox(card, values=names, state="readonly", width=24)
        if names:
            self.package_box.current(0)
        self.package_box.grid(row=2, column=1, sticky="w")

        tk.Button(card, text="Show subscriptions", width=24,
                  command=self.refresh_subs).grid(row=3, column=1, pady=(10, 0), sticky="w")
        tk.Button(card, text="Subscribe", width=24,
                  command=self.on_subscribe).grid(row=4, column=1, pady=5, sticky="w")
        tk.Button(card, text="Pay current subscription", width=24,
                  command=self.on_pay).grid(row=5, column=1, pady=5, sticky="w")
        tk.Button(card, text="Check in today", width=24,
                  command=self.on_check_in).grid(row=6, column=1, pady=(5, 0), sticky="w")

        right = tk.Frame(body)
        right.pack(side="left", fill="both", expand=True)

        self.message = tk.Label(right, text="", fg=theme.ACCENT, font=("Segoe UI", 10, "bold"))
        self.message.pack(anchor="w")

        columns = ("id", "package", "start", "end", "price", "status", "payment")
        self.subs_table = ttk.Treeview(right, columns=columns, show="headings", height=6)
        for col, label, width in (
            ("id", "ID", 40),
            ("package", "Package", 100),
            ("start", "Start", 90),
            ("end", "End", 90),
            ("price", "Price (EGP)", 80),
            ("status", "Status", 70),
            ("payment", "Payment", 70),
        ):
            self.subs_table.heading(col, text=label)
            self.subs_table.column(col, width=width, anchor="center")
        self.subs_table.tag_configure("odd", background=theme.STRIPE)
        self.subs_table.tag_configure("ok", foreground=theme.GREEN)       # paid and active
        self.subs_table.tag_configure("unpaid", foreground=theme.AMBER)   # unpaid
        self.subs_table.tag_configure("expired", foreground=theme.RED)    # expired
        self.subs_table.pack(fill="both", expand=True, pady=5)

    def refresh_member_list(self):
        members = search_members("", "all")
        self.member_box["values"] = [
            m["full_name"] + " (#" + str(m["id"]) + ")" for m in members
        ]

    def member_id(self):
        picked = self.member_box.get()
        if "#" not in picked:
            raise ValueError("Choose a member from the list first")
        return int(picked.split("#")[-1].rstrip(")"))

    def refresh_subs(self):
        self.refresh_member_list()
        for row in self.subs_table.get_children():
            self.subs_table.delete(row)
        try:
            rows = list_subscriptions(self.member_id())
        except ValueError as e:
            messagebox.showerror("Not allowed", str(e))
            return
        for i, r in enumerate(rows):
            if r["payment"] == "Unpaid":
                tags = ["unpaid"]
            elif r["status"] == "Expired":
                tags = ["expired"]
            else:
                tags = ["ok"]
            if i % 2:
                tags.append("odd")
            self.subs_table.insert("", "end", values=(
                r["id"], r["package"], r["start_date"], r["end_date"],
                r["price_piastres"] / 100, r["status"], r["payment"],
            ), tags=tags)

    def run(self, action):
        try:
            text = action()
        except ValueError as e:
            messagebox.showerror("Not allowed", str(e))
            return
        self.message.config(text=text, fg=theme.ACCENT)
        messagebox.showinfo("Done", text)
        self.refresh_subs()

    def on_subscribe(self):
        def action():
            package = self.packages[self.package_box.current()]
            sub_id = subscribe(self.member_id(), package["id"])
            return "Subscription created, id " + str(sub_id)
        self.run(action)

    def on_pay(self):
        def action():
            sub = active_subscription(self.member_id())
            if sub is None:
                raise ValueError("No active subscription for this member")
            pay_subscription(sub["id"])
            return "Payment saved for subscription " + str(sub["id"])
        self.run(action)

    def on_check_in(self):
        def action():
            return "Checked in on " + check_in(self.member_id())
        self.run(action)
