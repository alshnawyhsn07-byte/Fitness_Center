from database.connection import get_connection
from utils.security import hash_password, verify_password

VALID_ROLES = ("manager", "reception")


def create_user(username, password, role):
    if role not in VALID_ROLES:
        raise ValueError("Role must be manager or reception")
    if not username or not password:
        raise ValueError("Username and password are required")

    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, hash_password(password), role),
        )
        conn.commit()
    finally:
        conn.close()


def login(username, password):
    """Returns the user as a dict if login is correct, otherwise None."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, username, password_hash, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        return None
    if not verify_password(password, row["password_hash"]):
        return None
    return {"id": row["id"], "username": row["username"], "role": row["role"]}


if __name__ == "__main__":
    try:
        create_user("admin", "admin123", "manager")
        print("Created admin")
    except Exception as e:
        print("Skip create:", e)

    print("Good login:", login("admin", "admin123"))
    print("Bad password:", login("admin", "wrong"))
    print("Unknown user:", login("nobody", "x"))