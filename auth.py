"""
auth.py
Authentication and account management for the Smart Campus Event Management System.

This module depends on database.py providing get_connection().
It does not create database tables and does not display an interface on import.
"""

import hashlib
import hmac
import re
import secrets
import sqlite3

import streamlit as st

from database import get_connection


# --------------------------------------------------
# 1. PASSWORD HASHING
# --------------------------------------------------

def hash_password(password):
    """Return a salted PBKDF2-SHA256 password string in salt$hash format."""
    salt = secrets.token_hex(16)

    password_bytes = password.encode("utf-8")
    salt_bytes = salt.encode("utf-8")

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password_bytes,
        salt_bytes,
        600000
    ).hex()

    return salt + "$" + password_hash


def verify_password(password, stored_password):
    """Return True if password matches the stored salt$hash string."""
    try:
        salt, stored_hash = stored_password.split("$")

        # Check that the stored salt and hash have the expected format.
        if len(salt) != 32 or len(stored_hash) != 64:
            return False

        bytes.fromhex(salt)
        bytes.fromhex(stored_hash)

        password_bytes = password.encode("utf-8")
        salt_bytes = salt.encode("utf-8")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password_bytes,
            salt_bytes,
            600000
        ).hex()

        return hmac.compare_digest(new_hash, stored_hash)

    except (ValueError, TypeError, AttributeError):
        return False


# --------------------------------------------------
# 2. INPUT VALIDATION
# --------------------------------------------------

def valid_email(email):
    """Perform basic email-format validation."""
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    return re.fullmatch(pattern, email) is not None


def valid_contact(contact):
    """Accept an empty optional contact number or 8-15 digits."""
    if not contact:
        return True

    # Permit digits, spaces, hyphens and one optional leading plus.
    if re.fullmatch(r"\+?[0-9\s-]+", contact) is None:
        return False

    digit_count = sum(character.isdigit() for character in contact)
    return 8 <= digit_count <= 15


# --------------------------------------------------
# 3. STUDENT SIGNUP
# --------------------------------------------------

def student_signup(
    name,
    email,
    student_id,
    department,
    year,
    contact,
    password,
    confirm_password
):
    """
    Validate student details and insert a student account.
    Returns (success, message).
    """
    name = name.strip()
    email = email.strip().lower()
    student_id = student_id.strip().upper()
    department = department.strip()
    year = year.strip()
    contact = contact.strip()

    if not all((name, email, student_id, department, year,
                password, confirm_password)):
        return False, "Please fill in all required fields."

    if not valid_email(email):
        return False, "Please enter a valid email address."

    if not valid_contact(contact):
        return False, "Please enter a valid contact number."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if password != confirm_password:
        return False, "Passwords do not match."

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT user_id FROM users WHERE email = ?",
            (email,)
        )
        if cursor.fetchone() is not None:
            return False, "This email is already registered."

        cursor.execute(
            "SELECT user_id FROM users WHERE student_id = ?",
            (student_id,)
        )
        if cursor.fetchone() is not None:
            return False, "This USN is already registered."

        hashed_password = hash_password(password)

        cursor.execute(
            """
            INSERT INTO users
                (name, email, password, student_id,
                 department, year, contact, role)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name,
                email,
                hashed_password,
                student_id,
                department,
                year,
                contact if contact else None,
                "student"
            )
        )

        conn.commit()
        return True, "Student account created successfully."

    except sqlite3.IntegrityError:
        return False, "This email or USN is already registered."

    finally:
        conn.close()


# --------------------------------------------------
# 4. ORGANIZER ACCOUNT CREATION
# --------------------------------------------------

# --------------------------------------------------
# 5. LOGIN
# --------------------------------------------------

def login(email, password):
    """
    Authenticate a student.
    On success, save the agreed user dictionary in session state.
    Returns True on success and False on invalid credentials.
    """
    email = email.strip().lower()

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email = ? AND role = 'student'",
            (email,)
        )
        user = cursor.fetchone()

        if user is None:
            return False

        if not verify_password(password, user["password"]):
            return False

        st.session_state["user"] = {
            "user_id": user["user_id"],
            "name": user["name"],
            "email": user["email"],
            "student_id": user["student_id"],
            "department": user["department"],
            "year": user["year"],
            "contact": user["contact"],
            "role": user["role"]
        }

        return True

    finally:
        conn.close()


# --------------------------------------------------
# 6. LOGOUT
# --------------------------------------------------

def logout():
    """Clear the logged-in user and rerun the Streamlit application."""
    st.session_state["user"] = None
    st.rerun()


# --------------------------------------------------
# 7. LOGIN AND STUDENT SIGNUP INTERFACE
# --------------------------------------------------

def show_auth():
    """Display login and student signup tabs."""
    if "user" not in st.session_state:
        st.session_state["user"] = None

    st.header("Student Access")
    st.write("Log in or create a student account to continue.")

    login_tab, signup_tab = st.tabs(["Login", "Student Signup"])

    with login_tab:
        st.subheader("Login")

        with st.form("login_form"):
            email = st.text_input("College Email")
            password = st.text_input("Password", type="password")
            login_button = st.form_submit_button("Login", type="primary", width="stretch")

            if login_button:
                if not email.strip() or not password:
                    st.error("Please enter your email and password.")
                elif login(email, password):
                    st.success("Login successful.")
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

    with signup_tab:
        st.subheader("Create Student Account")

        with st.form("signup_form"):
            name = st.text_input("Full Name")
            email = st.text_input("College Email Address")
            student_id = st.text_input("College USN")
            department = st.text_input("Department")
            year = st.text_input("Academic Year / Semester")
            contact = st.text_input("Contact Number (Optional)")
            password = st.text_input("Create Password", type="password")
            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            signup_button = st.form_submit_button("Create Account", type="primary", width="stretch")

            if signup_button:
                success, message = student_signup(
                    name,
                    email,
                    student_id,
                    department,
                    year,
                    contact,
                    password,
                    confirm_password
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)
