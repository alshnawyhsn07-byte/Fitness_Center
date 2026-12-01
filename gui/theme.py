"""Shared look for the app: colors, fonts and widget styles.

The app has two palettes, light and dark. set_mode() switches
between them and remembers the choice in settings.txt.
Call apply_theme(root) once, right after creating the main window,
before building any widgets.
"""
from pathlib import Path
from tkinter import ttk

# The two palettes. Every color name exists in both,
# so the same widgets work in light and dark.
PALETTES = {
    "light": {
        "BG": "#f2f4f8",           # soft off-white app background
        "HEADER": "#ffffff",       # white bar behind the app title
        "CARD": "#ffffff",         # white cards, tables and entries
        "STRIPE": "#eef1f6",       # light grey row for striped tables
        "BORDER": "#dfe3ec",       # subtle border for cards and tables
        "ACCENT": "#4f5bd5",       # indigo: buttons, headers, selected row
        "ACCENT_DARK": "#3f49b8",  # deeper indigo when a button is pressed
        "TEXT": "#232838",         # dark slate text, readable on white
        "SUBTLE": "#7a8299",       # muted grey for hints and secondary text
        "GREEN": "#2f9e44",        # active / paid
        "AMBER": "#e8890c",        # suspended / unpaid
        "RED": "#e03131",          # expired
    },
    "dark": {
        "BG": "#1a1d29",           # deep blue-charcoal app background
        "HEADER": "#14161f",       # darker bar behind the app title
        "CARD": "#252a3a",         # lifted cards, tables and entries
        "STRIPE": "#2d3347",       # lighter row for striped tables
        "BORDER": "#3a4160",       # subtle border for cards and tables
        "ACCENT": "#6d77f2",       # brighter indigo so it pops on dark
        "ACCENT_DARK": "#5560e0",  # deeper indigo when a button is pressed
        "TEXT": "#e8eaf6",         # soft blue-white text, readable on dark
        "SUBTLE": "#9aa0c3",       # muted grey-blue for hints
        "GREEN": "#3fb950",        # active / paid, brightened for dark
        "AMBER": "#e8a33d",        # suspended / unpaid, brightened for dark
        "RED": "#f06055",          # expired, brightened for dark
    },
}

WHITE = "#ffffff"  # same in both palettes
FONT = ("Segoe UI", 11)

SETTINGS_FILE = Path("settings.txt")


def load_mode():
    """Reads the saved mode. Returns 'light' when nothing is saved."""
    try:
        mode = SETTINGS_FILE.read_text().strip()
    except OSError:
        return "light"
    return mode if mode in PALETTES else "light"


def save_mode(mode):
    """Remembers the chosen mode for the next program run."""
    SETTINGS_FILE.write_text(mode)


def apply_palette(mode):
    """Copies one palette into the shared color names."""
    global MODE, BG, HEADER, CARD, STRIPE, BORDER
    global ACCENT, ACCENT_DARK, TEXT, SUBTLE, GREEN, AMBER, RED
    MODE = mode
    palette = PALETTES[mode]
    BG = palette["BG"]
    HEADER = palette["HEADER"]
    CARD = palette["CARD"]
    STRIPE = palette["STRIPE"]
    BORDER = palette["BORDER"]
    ACCENT = palette["ACCENT"]
    ACCENT_DARK = palette["ACCENT_DARK"]
    TEXT = palette["TEXT"]
    SUBTLE = palette["SUBTLE"]
    GREEN = palette["GREEN"]
    AMBER = palette["AMBER"]
    RED = palette["RED"]


def set_mode(mode):
    """Switches the active palette and saves the choice."""
    apply_palette(mode)
    save_mode(mode)


apply_palette(load_mode())  # start with the saved palette


def apply_theme(root):
    root.configure(bg=BG)
    root.option_add("*Font", FONT)
    root.option_add("*Frame.Background", BG)
    root.option_add("*Label.Background", BG)
    root.option_add("*Label.Foreground", TEXT)
    root.option_add("*Button.Background", ACCENT)
    root.option_add("*Button.Foreground", WHITE)
    root.option_add("*Button.activeBackground", ACCENT_DARK)
    root.option_add("*Button.activeForeground", WHITE)
    root.option_add("*Button.Relief", "flat")
    root.option_add("*Button.padX", 10)
    root.option_add("*Button.padY", 6)
    root.option_add("*Entry.Background", CARD)
    root.option_add("*Entry.Foreground", TEXT)
    root.option_add("*Entry.insertBackground", TEXT)
    root.option_add("*Entry.highlightBackground", BORDER)
    root.option_add("*Entry.highlightColor", ACCENT)
    root.option_add("*Entry.highlightThickness", 1)
    root.option_add("*Entry.selectBackground", ACCENT)
    root.option_add("*Entry.selectForeground", WHITE)

    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(".", background=BG, foreground=TEXT, fieldbackground=CARD)
    style.configure("TNotebook", background=BG, bordercolor=BORDER)
    style.configure("TNotebook.Tab", padding=(18, 8), font=("Segoe UI", 11, "bold"),
                    background=CARD, foreground=TEXT, bordercolor=BORDER)
    style.map("TNotebook.Tab",
              background=[("selected", ACCENT)],
              foreground=[("selected", WHITE)])

    style.configure("Treeview", rowheight=30, background=CARD,
                    fieldbackground=CARD, foreground=TEXT,
                    bordercolor=BORDER, borderwidth=1)
    style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"),
                    background=ACCENT, foreground=WHITE, relief="flat")
    # Keep the heading colored while the mouse hovers or clicks it,
    # otherwise Tk falls back to its default pale color.
    style.map("Treeview.Heading",
              background=[("active", ACCENT_DARK), ("pressed", ACCENT_DARK)],
              foreground=[("active", WHITE), ("pressed", WHITE)])
    style.map("Treeview", background=[("selected", ACCENT)],
              foreground=[("selected", WHITE)])

    style.configure("TCombobox", padding=4, fieldbackground=CARD,
                    background=CARD, foreground=TEXT, arrowcolor=ACCENT,
                    bordercolor=BORDER)
    style.map("TCombobox",
              fieldbackground=[("readonly", CARD)],
              foreground=[("readonly", TEXT)],
              selectbackground=[("readonly", CARD)],
              selectforeground=[("readonly", TEXT)])
    root.option_add("*TCombobox*Listbox.background", CARD)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
    root.option_add("*TCombobox*Listbox.selectForeground", WHITE)
