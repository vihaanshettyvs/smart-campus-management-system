from datetime import date, timedelta
from database import get_connection, init_db


def seed_events():
    """Populate the database with predefined campus events."""

    init_db()

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Internal organizer record.
        # This account cannot log in.
        cursor.execute("""
            INSERT OR IGNORE INTO users
                (name, email, password, role)
            VALUES (?, ?, ?, ?)
        """, (
            "Campus Event Committee",
            "committee@example.invalid",
            "DISABLED",
            "organizer"
        ))

        cursor.execute("""
            SELECT user_id FROM users
            WHERE email = ?
        """, ("committee@example.invalid",))

        organizer_id = cursor.fetchone()["user_id"]

        today = date.today()

        events = [
            (
                "Python Programming Workshop",
                "A hands-on workshop covering Python fundamentals "
                "and practical programming exercises.",
                "Technical", 7, "10:00",
                "Computer Science Lab", 60
            ),
            (
                "Campus Hackathon",
                "Collaborate in teams to develop innovative "
                "solutions to real-world problems.",
                "Technical", 14, "09:00",
                "Main Auditorium", 100
            ),
            (
                "Robotics Workshop",
                "Learn the fundamentals of robotics, "
                "sensors and microcontrollers.",
                "Technical", 10, "11:00",
                "Electronics Lab", 40
            ),
            (
                "Cultural Fest",
                "Celebrate music, dance, art and "
                "student performances.",
                "Cultural", 21, "16:00",
                "College Open Grounds", 300
            ),
            (
                "Intercollege Debate",
                "Participate in competitive debates "
                "on contemporary issues.",
                "Literary", 12, "10:30",
                "Seminar Hall", 50
            ),
            (
                "Photography Competition",
                "Showcase your creativity through "
                "campus-themed photography.",
                "Creative", 9, "14:00",
                "Student Activity Centre", 80
            ),
            (
                "Entrepreneurship Seminar",
                "Explore startup ideas, innovation "
                "and entrepreneurship.",
                "Entrepreneurship", 16, "11:00",
                "Main Auditorium", 150
            ),
            (
                "Football Tournament",
                "Participate in an exciting campus "
                "football tournament.",
                "Sports", 18, "08:00",
                "College Sports Ground", 64
            )
        ]

        added = 0

        for event in events:

            name, description, category, days, time, venue, capacity = event

            event_date = today + timedelta(days=days)
            deadline = event_date - timedelta(days=1)

            # Prevent duplicate events
            cursor.execute("""
                SELECT event_id FROM events
                WHERE event_name = ?
                AND organizer_id = ?
            """, (name, organizer_id))

            if cursor.fetchone() is not None:
                continue

            cursor.execute("""
                INSERT INTO events (
                    event_name, description, category,
                    date, time, venue, organizer_id,
                    deadline, capacity, attachment, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                name,
                description,
                category,
                event_date.isoformat(),
                time,
                venue,
                organizer_id,
                deadline.isoformat(),
                capacity,
                None,
                "published"
            ))

            added += 1

        conn.commit()

        print(f"{added} new events added successfully.")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    seed_events()
