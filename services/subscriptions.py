from datetime import date, timedelta
from database.connection import get_connection


def add_package(name, price_egp, duration_days):
    """Price comes in pounds, stored in piastres (integers, no float errors)."""
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO packages (name, price_piastres, duration_days) VALUES (?, ?, ?)",
            (name, round(price_egp * 100), duration_days),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def list_packages():
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM packages ORDER BY duration_days").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def subscribe(member_id, package_id, start=None):
    start = start or date.today()
    conn = get_connection()
    try:
        member = conn.execute(
            "SELECT 1 FROM members WHERE id = ?", (member_id,)
        ).fetchone()
        if member is None:
            raise ValueError("Member not found")

        pkg = conn.execute(
            "SELECT price_piastres, duration_days FROM packages WHERE id = ?",
            (package_id,),
        ).fetchone()
        if pkg is None:
            raise ValueError("Package not found")
        end = start + timedelta(days=pkg["duration_days"])
        cur = conn.execute(
            "INSERT INTO subscriptions "
            "(member_id, package_id, start_date, end_date, price_piastres) "
            "VALUES (?, ?, ?, ?, ?)",
            (member_id, package_id, start.isoformat(), end.isoformat(),
             pkg["price_piastres"]),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def active_subscription(member_id):
    """Returns the member's current subscription, or None if expired."""
    today = date.today().isoformat()
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM subscriptions "
            "WHERE member_id = ? AND start_date <= ? AND end_date >= ? "
            "ORDER BY end_date DESC LIMIT 1",
            (member_id, today, today),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def list_subscriptions(member_id):
    """All subscriptions of a member, newest first, with status and paid flag."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT s.id, p.name AS package, s.start_date, s.end_date, "
            "s.price_piastres, "
            "CASE WHEN date('now') BETWEEN s.start_date AND s.end_date "
            "THEN 'Active' ELSE 'Expired' END AS status, "
            "CASE WHEN pay.id IS NULL THEN 'Unpaid' ELSE 'Paid' END AS payment "
            "FROM subscriptions s "
            "JOIN packages p ON p.id = s.package_id "
            "LEFT JOIN payments pay ON pay.subscription_id = s.id "
            "WHERE s.member_id = ? ORDER BY s.start_date DESC",
            (member_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


if __name__ == "__main__":
    if not list_packages():
        add_package("Monthly", 500, 30)
        add_package("3 Months", 1300, 90)
    for p in list_packages():
        print("Package:", p["name"], p["price_piastres"] / 100, "EGP,", p["duration_days"], "days")

    sid = subscribe(1, 1)
    print("Subscription id:", sid)
    print("Active:", active_subscription(1))
