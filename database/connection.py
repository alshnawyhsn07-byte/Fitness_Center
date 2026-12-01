import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "fitness_center.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


if __name__ == "__main__":
    conn = get_connection()
    print("SQLite version:", sqlite3.sqlite_version)
    print("Foreign keys:", conn.execute("PRAGMA foreign_keys").fetchone()[0])
    conn.close()