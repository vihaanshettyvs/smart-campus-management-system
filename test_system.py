import unittest
import tempfile
from pathlib import Path
from datetime import date, timedelta
from unittest.mock import patch

import database
import auth
import student
import events


class TestSmartCampus(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db = database.DB_PATH

        database.DB_PATH = (
            Path(self.temp_dir.name) / "test.db"
        )

        database.init_db()
        events.seed_events()

        auth.student_signup(
            "Test Student",
            "student@example.com",
            "TEST001",
            "CSE",
            "1",
            "",
            "TestPass123",
            "TestPass123"
        )

        conn = database.get_connection()

        self.user = dict(conn.execute(
            "SELECT * FROM users WHERE student_id = ?",
            ("TEST001",)
        ).fetchone())

        self.event_id = conn.execute(
            "SELECT event_id FROM events LIMIT 1"
        ).fetchone()["event_id"]

        conn.close()


    def tearDown(self):

        database.DB_PATH = self.original_db
        self.temp_dir.cleanup()


    def test_password_hashing(self):

        hashed = auth.hash_password("TestPass123")

        self.assertNotEqual(hashed, "TestPass123")
        self.assertTrue(
            auth.verify_password("TestPass123", hashed)
        )
        self.assertFalse(
            auth.verify_password("WrongPassword", hashed)
        )


    def test_unique_password_salts(self):

        first = auth.hash_password("SamePassword")
        second = auth.hash_password("SamePassword")

        self.assertNotEqual(first, second)


    def test_duplicate_email(self):

        success, message = auth.student_signup(
            "Another Student",
            "student@example.com",
            "TEST002",
            "CSE",
            "1",
            "",
            "TestPass123",
            "TestPass123"
        )

        self.assertFalse(success)


    def test_duplicate_usn(self):

        success, message = auth.student_signup(
            "Another Student",
            "another@example.com",
            "TEST001",
            "CSE",
            "1",
            "",
            "TestPass123",
            "TestPass123"
        )

        self.assertFalse(success)


    def test_invalid_email(self):

        success, message = auth.student_signup(
            "Another Student",
            "invalid-email",
            "TEST002",
            "CSE",
            "1",
            "",
            "TestPass123",
            "TestPass123"
        )

        self.assertFalse(success)


    def test_password_mismatch(self):

        success, message = auth.student_signup(
            "Another Student",
            "another@example.com",
            "TEST002",
            "CSE",
            "1",
            "",
            "TestPass123",
            "Different123"
        )

        self.assertFalse(success)


    def test_event_seeding(self):

        events.seed_events()

        conn = database.get_connection()

        count = conn.execute(
            "SELECT COUNT(*) FROM events"
        ).fetchone()[0]

        conn.close()

        self.assertEqual(count, 8)


    def test_successful_registration(self):

        with patch(
            "student.get_current_student",
            return_value=self.user
        ):
            success, message = student.register_student(
                self.event_id
            )

        self.assertTrue(success)


    def test_duplicate_registration(self):

        with patch(
            "student.get_current_student",
            return_value=self.user
        ):
            first, _ = student.register_student(self.event_id)
            second, _ = student.register_student(self.event_id)

        self.assertTrue(first)
        self.assertFalse(second)


    def test_closed_event(self):

        conn = database.get_connection()

        conn.execute(
            "UPDATE events SET status = 'closed' "
            "WHERE event_id = ?",
            (self.event_id,)
        )

        conn.commit()
        conn.close()

        with patch(
            "student.get_current_student",
            return_value=self.user
        ):
            success, _ = student.register_student(self.event_id)

        self.assertFalse(success)


    def test_expired_deadline(self):

        yesterday = date.today() - timedelta(days=1)

        conn = database.get_connection()

        conn.execute(
            "UPDATE events SET deadline = ? WHERE event_id = ?",
            (yesterday.isoformat(), self.event_id)
        )

        conn.commit()
        conn.close()

        with patch(
            "student.get_current_student",
            return_value=self.user
        ):
            success, _ = student.register_student(self.event_id)

        self.assertFalse(success)


    def test_unauthenticated_registration(self):

        with patch(
            "student.get_current_student",
            return_value=None
        ):
            success, _ = student.register_student(self.event_id)

        self.assertFalse(success)


    def test_registration_history(self):

        with patch(
            "student.get_current_student",
            return_value=self.user
        ):
            student.register_student(self.event_id)
            history = student.fetch_my_registrations()

        self.assertEqual(len(history), 1)


    def test_capacity_limit(self):

        conn = database.get_connection()

        conn.execute(
            "UPDATE events SET capacity = 1 WHERE event_id = ?",
            (self.event_id,)
        )

        conn.commit()
        conn.close()

        with patch(
            "student.get_current_student",
            return_value=self.user
        ):
            first, _ = student.register_student(self.event_id)

        auth.student_signup(
            "Second Student",
            "second@example.com",
            "TEST002",
            "CSE",
            "1",
            "",
            "TestPass123",
            "TestPass123"
        )

        conn = database.get_connection()

        second_user = dict(conn.execute(
            "SELECT * FROM users WHERE student_id = 'TEST002'"
        ).fetchone())

        conn.close()

        with patch(
            "student.get_current_student",
            return_value=second_user
        ):
            second, _ = student.register_student(self.event_id)

        self.assertTrue(first)
        self.assertFalse(second)


    def test_past_event(self):

        yesterday = date.today() - timedelta(days=1)

        conn = database.get_connection()

        conn.execute(
            "UPDATE events SET date = ? WHERE event_id = ?",
            (yesterday.isoformat(), self.event_id)
        )

        conn.commit()
        conn.close()

        with patch(
            "student.get_current_student",
            return_value=self.user
        ):
            success, _ = student.register_student(self.event_id)

        self.assertFalse(success)


if __name__ == "__main__":
    unittest.main(verbosity=2)
