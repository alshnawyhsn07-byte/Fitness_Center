from database.connection import get_connection

MEMBERS_TABLE = """
CREATE TABLE IF NOT EXISTS members (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name    TEXT    NOT NULL,
    phone        TEXT    NOT NULL UNIQUE,
    is_suspended INTEGER NOT NULL DEFAULT 0 CHECK (is_suspended IN (0, 1)),
    created_at   TEXT    NOT NULL DEFAULT (date('now'))
)
"""

PACKAGES_TABLE = """
CREATE TABLE IF NOT EXISTS packages (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    name           TEXT    NOT NULL UNIQUE,
    price_piastres INTEGER NOT NULL CHECK (price_piastres > 0),
    duration_days  INTEGER NOT NULL CHECK (duration_days > 0)
)
"""

SUBSCRIPTIONS_TABLE = """
CREATE TABLE IF NOT EXISTS subscriptions (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id      INTEGER NOT NULL REFERENCES members(id),
    package_id     INTEGER NOT NULL REFERENCES packages(id),
    start_date     TEXT    NOT NULL,
    end_date       TEXT    NOT NULL,
    price_piastres INTEGER NOT NULL CHECK (price_piastres > 0),
    CHECK (end_date > start_date)
)
"""

PAYMENTS_TABLE = """
CREATE TABLE IF NOT EXISTS payments (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    subscription_id INTEGER NOT NULL UNIQUE REFERENCES subscriptions(id),
    amount_piastres INTEGER NOT NULL CHECK (amount_piastres > 0),
    paid_at         TEXT    NOT NULL DEFAULT (datetime('now'))
)
"""

ATTENDANCE_TABLE = """
CREATE TABLE IF NOT EXISTS attendance (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id  INTEGER NOT NULL REFERENCES members(id),
    visit_date TEXT    NOT NULL,
    check_in   TEXT    NOT NULL DEFAULT (time('now', 'localtime')),
    UNIQUE (member_id, visit_date)
)
"""

USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('manager', 'reception'))
)
"""


def create_tables():
    conn = get_connection()
    conn.execute(MEMBERS_TABLE)
    conn.execute(PACKAGES_TABLE)
    conn.execute(SUBSCRIPTIONS_TABLE)
    conn.execute(PAYMENTS_TABLE)
    conn.execute(ATTENDANCE_TABLE)
    conn.execute(USERS_TABLE)
    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    conn = get_connection()
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
    print([r["name"] for r in rows])
    conn.close()