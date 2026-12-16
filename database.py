import sqlite3
from pathlib import Path


# Project paths
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "campus_events.db"
UPLOAD_DIR = BASE_DIR / "uploads"


def get_connection():
    """Connect to the SQLite database."""

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():
    """Create all three database tables."""

    conn = get_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            student_id TEXT UNIQUE,
            department TEXT,
            year TEXT,
            contact TEXT,
            role TEXT NOT NULL
                CHECK(role IN ('student', 'organizer'))
        )
    """)

    # Events table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_name TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            venue TEXT NOT NULL,
            organizer_id INTEGER NOT NULL,
            deadline TEXT,
            capacity INTEGER,
            attachment TEXT,
            status TEXT NOT NULL DEFAULT 'draft'
                CHECK(status IN ('draft', 'published', 'closed')),

            FOREIGN KEY (organizer_id)
                REFERENCES users(user_id)
        )
    """)

    # Registrations table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS registrations (
            registration_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL,
            registration_date TEXT NOT NULL,

            FOREIGN KEY (student_id)
                REFERENCES users(user_id),

            FOREIGN KEY (event_id)
                REFERENCES events(event_id),

            UNIQUE(student_id, event_id)
        )
    """)

    conn.commit()
    conn.close()

    UPLOAD_DIR.mkdir(exist_ok=True)


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
    print("Database location:", DB_PATH)
