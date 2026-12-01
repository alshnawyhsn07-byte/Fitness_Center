from datetime import date, timedelta
from database.connection import get_connection


def revenue_summary():
    """Total money collected and number of payments."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS n, COALESCE(SUM(amount_piastres), 0) AS total "
            "FROM payments"
        ).fetchone()
        return {"payments": row["n"], "total_egp": row["total"] / 100}
    finally:
        conn.close()


def revenue_by_package():
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT pk.name AS package, COUNT(*) AS sold, "
            "SUM(p.amount_piastres) / 100.0 AS total_egp "
            "FROM payments p "
            "JOIN subscriptions s ON s.id = p.subscription_id "
            "JOIN packages pk ON pk.id = s.package_id "
            "GROUP BY pk.id ORDER BY total_egp DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def active_members_count():
    today = date.today().isoformat()
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT COUNT(DISTINCT member_id) AS n FROM subscriptions "
            "WHERE start_date <= ? AND end_date >= ?",
            (today, today),
        ).fetchone()
        return row["n"]
    finally:
        conn.close()


def attendance_per_day():
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT visit_date, COUNT(*) AS visits FROM attendance "
            "GROUP BY visit_date ORDER BY visit_date DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def dashboard_stats():
    """The four live numbers shown as cards on the dashboard tab."""
    today = date.today()
    today_s = today.isoformat()
    month_start = today.replace(day=1).isoformat()
    soon = (today + timedelta(days=7)).isoformat()
    conn = get_connection()
    try:
        active = conn.execute(
            "SELECT COUNT(DISTINCT member_id) AS n FROM subscriptions "
            "WHERE start_date <= ? AND end_date >= ?",
            (today_s, today_s),
        ).fetchone()["n"]
        visits_today = conn.execute(
            "SELECT COUNT(*) AS n FROM attendance WHERE visit_date = ?",
            (today_s,),
        ).fetchone()["n"]
        revenue_month = conn.execute(
            "SELECT COALESCE(SUM(amount_piastres), 0) AS total FROM payments "
            "WHERE date(paid_at) >= ?",
            (month_start,),
        ).fetchone()["total"]
        expiring = conn.execute(
            "SELECT COUNT(*) AS n FROM subscriptions "
            "WHERE end_date >= ? AND end_date <= ?",
            (today_s, soon),
        ).fetchone()["n"]
        return {
            "active_members": active,
            "visits_today": visits_today,
            "revenue_month_egp": revenue_month / 100,
            "expiring_soon": expiring,
        }
    finally:
        conn.close()


if __name__ == "__main__":
    print("Revenue:", revenue_summary())
    print("By package:", revenue_by_package())
    print("Active members:", active_members_count())
    print("Attendance per day:", attendance_per_day())
    print("Dashboard:", dashboard_stats())
