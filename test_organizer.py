import csv
import unittest
import tempfile
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import database
import organizer
from events import seed_events


class TestOrganizer(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.original_db = database.DB_PATH
        database.DB_PATH = Path(self.temp.name) / "test.db"

        seed_events()

        conn = database.get_connection()

        self.user = dict(conn.execute("""
            SELECT user_id, name, role FROM users
            WHERE role = 'organizer'
        """).fetchone())

        self.event_id = conn.execute("""
            SELECT event_id FROM events
            ORDER BY event_id LIMIT 1
        """).fetchone()["event_id"]

        cursor = conn.execute("""
            INSERT INTO users
            (name, email, password, student_id,
             department, year, role)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            "Test Student", "test@example.com",
            "TEST_ONLY", "TEST001", "CSE", "1", "student"
        ))

        conn.execute("""
            INSERT INTO registrations
            (student_id, event_id, registration_date)
            VALUES (?, ?, ?)
        """, (
            cursor.lastrowid, self.event_id,
            "2026-12-17 10:00:00"
        ))

        conn.commit()
        conn.close()

    def tearDown(self):
        database.DB_PATH = self.original_db
        self.temp.cleanup()

    def test_event_summary(self):
        with patch.object(
            organizer, "get_current_organizer",
            return_value=self.user
        ):
            events = organizer.fetch_events()
            self.assertEqual(len(events), 8)
            self.assertEqual(
                sum(e["registered_count"] for e in events), 1
            )

    def test_event_registrations(self):
        with patch.object(
            organizer, "get_current_organizer",
            return_value=self.user
        ):
            rows = organizer.fetch_registrations(self.event_id)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["USN"], "TEST001")

    def test_consolidated_report(self):
        with patch.object(
            organizer, "get_current_organizer",
            return_value=self.user
        ):
            self.assertEqual(
                len(organizer.fetch_registrations()), 1
            )

    def test_unauthorized_access(self):
        with patch.object(
            organizer, "get_current_organizer",
            return_value=None
        ):
            self.assertEqual(organizer.fetch_events(), [])
            self.assertEqual(organizer.fetch_registrations(), [])

    def test_student_role_rejected(self):
        with patch.object(
            organizer.st, "session_state",
            {"user": {"user_id": 99, "role": "student"}}
        ):
            self.assertIsNone(organizer.get_current_organizer())

    def test_other_organizer_isolation(self):
        with patch.object(
            organizer, "get_current_organizer",
            return_value={"user_id": 999, "role": "organizer"}
        ):
            self.assertEqual(organizer.fetch_events(), [])
            self.assertEqual(organizer.fetch_registrations(), [])

    def test_csv_export(self):
        with patch.object(
            organizer, "get_current_organizer",
            return_value=self.user
        ):
            rows = organizer.fetch_registrations()

        data = organizer.generate_csv(rows).decode("utf-8-sig")
        parsed = list(csv.DictReader(StringIO(data)))

        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["USN"], "TEST001")
        self.assertEqual(parsed[0]["Name"], "Test Student")

    def test_empty_csv(self):
        data = organizer.generate_csv([]).decode("utf-8-sig")
        self.assertIn("USN", data)
        self.assertEqual(
            list(csv.DictReader(StringIO(data))), []
        )

    def test_csv_formula_protection(self):
        for value in ["=1+1", "+123", "-123", "@SUM(A1)"]:
            self.assertTrue(
                organizer.safe_csv_value(value).startswith("'")
            )


if __name__ == "__main__":
    unittest.main()
