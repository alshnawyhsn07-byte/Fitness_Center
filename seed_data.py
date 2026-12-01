"""Seed demo data for the Fitness Center project.

Run with:  python seed_data.py
Safe to re-run: it clears the demo tables and refills them from scratch.
The users table is never cleared: the script only makes sure the two
demo staff accounts exist (admin for the manager, reception for reception).
Recent activity is spread over the last 30 days, so the dashboard and the
reports look alive from the first run.
"""
from datetime import date, timedelta

from database.connection import get_connection
from database.schema import create_tables
from services.members import add_member, set_suspended
from services.subscriptions import add_package, subscribe
from services.billing import pay_subscription, check_in
from services.auth import create_user


def ensure_demo_users():
    """Create the two demo staff accounts if they are missing. Never deletes users."""
    conn = get_connection()
    try:
        existing = {row["username"] for row in conn.execute("SELECT username FROM users")}
    finally:
        conn.close()
    if "admin" not in existing:
        create_user("admin", "admin123", "manager")
    if "reception" not in existing:
        create_user("reception", "reception123", "reception")


def clear_demo_data():
    """Delete demo rows only. The users table keeps the admin login."""
    conn = get_connection()
    try:
        for table in ("attendance", "payments", "subscriptions", "members", "packages"):
            conn.execute("DELETE FROM " + table)
        conn.commit()
    finally:
        conn.close()


def fill_history(backdated, expired, visits):
    """One short connection for all direct-SQL history rows."""
    conn = get_connection()
    try:
        # Move each payment date to its subscription start, for realistic history
        for sub_id, start in backdated:
            conn.execute(
                "UPDATE payments SET paid_at = ? WHERE subscription_id = ?",
                (start.isoformat() + " 10:00:00", sub_id),
            )
        # Expired subscriptions were paid back then
        for sub_id, start in expired:
            price = conn.execute(
                "SELECT price_piastres FROM subscriptions WHERE id = ?", (sub_id,)
            ).fetchone()["price_piastres"]
            conn.execute(
                "INSERT INTO payments (subscription_id, amount_piastres, paid_at) "
                "VALUES (?, ?, ?)",
                (sub_id, price, start.isoformat() + " 10:00:00"),
            )
        # Past visits, one per day per member (the app's real rule)
        for member_id, day in visits:
            conn.execute(
                "INSERT INTO attendance (member_id, visit_date, check_in) "
                "VALUES (?, ?, ?)",
                (member_id, day.isoformat(), "18:30:00"),
            )
        conn.commit()
    finally:
        conn.close()


def seed():
    create_tables()
    ensure_demo_users()
    clear_demo_data()
    today = date.today()

    monthly = add_package("Monthly", 500, 30)
    quarterly = add_package("3 Months", 1300, 90)
    yearly = add_package("Yearly", 4500, 365)

    names = [
        ("Ahmed Ali", "01012345678"),
        ("Mohamed Samy", "01123456789"),
        ("Sara Adel", "01234567890"),
        ("Omar Khaled", "01098765432"),
        ("Mona Hassan", "01155512345"),
        ("Karim Nabil", "01227788991"),
        ("Aya Mostafa", "01066650123"),
        ("Youssef Ibrahim", "01511223344"),
        ("Hoda Tarek", "01009871234"),
        ("Ali Mahmoud", "01145678901"),
        ("Nour Ahmed", "01278120456"),
        ("Hassan Fathy", "01014789632"),
        ("Mariam Sherif", "01132165498"),
        ("Tamer Wael", "01201957346"),
        ("Dina Essam", "01063489215"),
    ]
    ids = [add_member(name, phone) for name, phone in names]
    m = dict(zip(range(1, 16), ids))

    # Active + paid subscriptions (paid through the app's real function)
    backdated = []
    active_paid = [
        (m[1], monthly, 10),
        (m[2], monthly, 10),
        (m[3], monthly, 25),
        (m[4], monthly, 27),
        (m[5], quarterly, 20),
        (m[6], quarterly, 15),
        (m[7], yearly, 100),
    ]
    for member_id, package_id, days_ago in active_paid:
        start = today - timedelta(days=days_ago)
        sub_id = subscribe(member_id, package_id, start=start)
        pay_subscription(sub_id)
        backdated.append((sub_id, start))

    # Expired subscriptions (payment inserted as history below)
    expired = []
    for member_id, package_id, days_ago in [(m[8], monthly, 40), (m[9], quarterly, 100)]:
        start = today - timedelta(days=days_ago)
        sub_id = subscribe(member_id, package_id, start=start)
        expired.append((sub_id, start))

    # Active but NOT paid yet (check-in must be blocked for them)
    subscribe(m[10], monthly, start=today - timedelta(days=2))
    subscribe(m[11], monthly, start=today - timedelta(days=1))
    subscribe(m[13], monthly, start=today - timedelta(days=3))

    # More paid members, and one more expired
    for member_id, package_id, days_ago in [(m[14], quarterly, 12)]:
        start = today - timedelta(days=days_ago)
        sub_id = subscribe(member_id, package_id, start=start)
        pay_subscription(sub_id)
        backdated.append((sub_id, start))
    start15 = today - timedelta(days=45)
    expired.append((subscribe(m[15], monthly, start=start15), start15))

    # Renewals: two old members came back today and paid today,
    # so this month's revenue is never zero
    for member_id in (m[8], m[15]):
        sub_id = subscribe(member_id, monthly, start=today)
        pay_subscription(sub_id)

    # Active + paid, then suspended (check-in must be blocked too)
    start12 = today - timedelta(days=5)
    sub12 = subscribe(m[12], monthly, start=start12)
    pay_subscription(sub12)
    backdated.append((sub12, start12))
    set_suspended(m[12], True)

    visits = [
        (m[1], today - timedelta(days=d)) for d in (1, 3, 5, 8, 12, 15, 19, 22, 26)
    ] + [
        (m[2], today - timedelta(days=d)) for d in (2, 4, 7, 10, 14, 18, 21, 25, 28)
    ] + [
        (m[3], today - timedelta(days=d)) for d in (1, 4, 9, 13, 17, 20, 24)
    ] + [
        (m[4], today - timedelta(days=d)) for d in (2, 5, 8, 11, 15, 19, 23, 26)
    ] + [
        (m[5], today - timedelta(days=d)) for d in (2, 5, 8, 12, 16, 19)
    ] + [
        (m[6], today - timedelta(days=d)) for d in (1, 3, 6, 9, 12, 14)
    ] + [
        (m[7], today - timedelta(days=d)) for d in (1, 5, 10, 15, 20, 25, 30)
    ] + [
        (m[14], today - timedelta(days=d)) for d in (2, 4, 6, 8, 11)
    ] + [
        (m[12], today - timedelta(days=d)) for d in (4, 5)
    ]
    fill_history(backdated, expired, visits)

    # Three real check-ins for today, through the app rule itself
    check_in(m[1])
    check_in(m[2])
    check_in(m[14])

    conn = get_connection()
    try:
        for table in ("members", "packages", "subscriptions", "payments", "attendance"):
            count = conn.execute("SELECT COUNT(*) FROM " + table).fetchone()[0]
            print(table + ":", count)
    finally:
        conn.close()
    print("Done. Three members checked in today; dashboard cards all have numbers.")
    print("Try in the app: pay member 10, 11 or 13, then check them in.")
    print("Demo logins: admin / admin123 (manager) - reception / reception123 (reception)")


if __name__ == "__main__":
    seed()
