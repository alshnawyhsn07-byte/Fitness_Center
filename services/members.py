import sqlite3
from database.connection import get_connection


def add_member(full_name, phone):
    if not full_name.strip() or not phone.strip():
        raise ValueError("Name and phone are required")
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO members (full_name, phone) VALUES (?, ?)",
            (full_name.strip(), phone.strip()),
        )
        conn.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError:
        raise ValueError("This phone number is already registered")
    finally:
        conn.close()


def search_members(text="", status="all"):
    """Search by name or phone, with optional status filter."""
    conn = get_connection()
    try:
        like = "%" + text.strip() + "%"
        sql = "SELECT * FROM members WHERE (full_name LIKE ? OR phone LIKE ?)"
        params = [like, like]
        if status == "active":
            sql += " AND is_suspended = 0"
        elif status == "suspended":
            sql += " AND is_suspended = 1"
        sql += " ORDER BY full_name"
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def set_suspended(member_id, suspended):
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE members SET is_suspended = ? WHERE id = ?",
            (1 if suspended else 0, member_id),
        )
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    try:
        mid = add_member("Ahmed Ali", "01000000001")
        print("Added member id:", mid)
    except ValueError as e:
        print("Skip add:", e)

    try:
        add_member("Someone Else", "01000000001")
    except ValueError as e:
        print("Duplicate blocked:", e)

    print("Search 'ahm':", search_members("ahm"))
    set_suspended(1, True)
    print("After suspend:", search_members("01000000001")[0]["is_suspended"])
    set_suspended(1, False)
