from database.connection import get_connection
from database.schema import create_tables
from services.auth import create_user
from gui.login_window import ask_login
from gui.main_window import MainWindow


def ensure_admin():
    """First run only: create a default manager so you can log in."""
    conn = get_connection()
    try:
        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    finally:
        conn.close()
    if count == 0:
        create_user("admin", "admin123", "manager")


def main():
    create_tables()
    ensure_admin()
    user = ask_login()
    if user:
        MainWindow(user).mainloop()


if __name__ == "__main__":
    main()