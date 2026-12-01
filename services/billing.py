import sqlite3
from datetime import date
from database.connection import get_connection
from services.subscriptions import active_subscription


def pay_subscription(subscription_id):
    """One full payment per subscription (no installments)."""
    conn = get_connection()
    try:
        sub = conn.execute(
            "SELECT price_piastres FROM subscriptions WHERE id = ?",
            (subscription_id,),
        ).fetchone()
        if sub is None:
            raise ValueError("Subscription not found")
        cur = conn.execute(
            "INSERT INTO payments (subscription_id, amount_piastres) VALUES (?, ?)",
            (subscription_id, sub["price_piastres"]),
        )
        conn.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError:
        raise ValueError("This subscription is already paid")
    finally:
        conn.close()


def check_in(member_id):
    """Register a visit for today. Returns the check-in time."""
    conn = get_connection()
    try:
        member = conn.execute(
            "SELECT is_suspended FROM members WHERE id = ?", (member_id,)
        ).fetchone()
        if member is None:
            raise ValueError("Member not found")
        if member["is_suspended"]:
            raise ValueError("Member is suspended")

        sub = active_subscription(member_id)
        if sub is None:
            raise ValueError("No active subscription")

        paid = conn.execute(
            "SELECT 1 FROM payments WHERE subscription_id = ?", (sub["id"],)
        ).fetchone()
        if paid is None:
            raise ValueError("Subscription is not paid yet")

        today = date.today().isoformat()
        try:
            conn.execute(
                "INSERT INTO attendance (member_id, visit_date) VALUES (?, ?)",
                (member_id, today),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            raise ValueError("Already checked in today")
        return today
    finally:
        conn.close()


if __name__ == "__main__":
    try:
        print("Check-in before paying:", check_in(1))
    except ValueError as e:
        print("Blocked:", e)

    try:
        print("Payment id:", pay_subscription(1))
    except ValueError as e:
        print("Skip pay:", e)

    try:
        print("Second payment:", pay_subscription(1))
    except ValueError as e:
        print("Blocked:", e)

    for _ in range(2):
        try:
            print("Checked in:", check_in(1))
        except ValueError as e:
            print("Blocked:", e)
