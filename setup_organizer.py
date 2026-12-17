from getpass import getpass
from database import get_connection
from events import seed_events
from auth import hash_password


def setup_organizer():
    seed_events()

    email = "committee@example.invalid"

    password = getpass("Set organizer password: ")
    confirm = getpass("Confirm organizer password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    if password != confirm:
        print("Passwords do not match.")
        return

    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE users
            SET password = ?
            WHERE email = ? AND role = 'organizer'
        """, (hash_password(password), email))

        if cursor.rowcount != 1:
            conn.rollback()
            print("Organizer account not found.")
            return

        conn.commit()

        print("\nOrganizer account activated successfully.")
        print("Login email:", email)

    finally:
        conn.close()


if __name__ == "__main__":
    setup_organizer()
