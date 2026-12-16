"""Student dashboard for the Smart Campus Event Management System."""

import sqlite3
from datetime import datetime, date
from pathlib import Path

import streamlit as st
from database import get_connection
from documents import generate_brochure, generate_confirmation

BASE_DIR = Path(__file__).resolve().parent


def get_current_student():
    """Return the logged-in student, or None if access is not allowed."""
    user = st.session_state.get("user")
    if isinstance(user, dict) and user.get("role") == "student":
        if isinstance(user.get("user_id"), int):
            return user
    return None


def fetch_published_events():
    """Read published events, organizer names and registration counts."""
    user = get_current_student()
    if user is None:
        return []
    connection = get_connection()
    try:
        return connection.execute("""
            SELECT e.*, u.name AS organizer_name,
                   (SELECT COUNT(*) FROM registrations r
                    WHERE r.event_id = e.event_id) AS registered_count,
                   EXISTS(SELECT 1 FROM registrations r
                          WHERE r.event_id = e.event_id
                          AND r.student_id = ?) AS already_registered
            FROM events e
            JOIN users u ON e.organizer_id = u.user_id
            WHERE e.status = 'published'
            ORDER BY CASE WHEN e.date || ' ' || e.time <= ?
                          THEN 1 ELSE 0 END, e.date, e.time, e.event_id
        """, (user["user_id"], datetime.now().strftime("%Y-%m-%d %H:%M"))).fetchall()
    finally:
        connection.close()


def filter_events(events, search_text, category):
    """Filter by event name (case-insensitive) and category."""
    results = []
    for event in events:
        name_matches = search_text.strip().casefold() in event["event_name"].casefold()
        category_matches = category is None or event["category"] == category
        if name_matches and category_matches:
            results.append(event)
    return results


def check_availability(event, now):
    """Return (can_register, message) using the supplied event record."""
    if event is None:
        return False, "This event does not exist."
    if event["status"] != "published":
        return False, "This event is not open for registration."
    try:
        start = datetime.strptime(event["date"] + " " + event["time"], "%Y-%m-%d %H:%M")
        if now >= start:
            return False, "This event has already started."
        if event["deadline"] is not None:
            deadline = date.fromisoformat(event["deadline"])
            if now.date() > deadline:
                return False, "The registration deadline has passed."
    except (ValueError, TypeError):
        return False, "The event has an invalid date or time. Contact the organizer."
    if event["already_registered"]:
        return False, "You have already registered for this event."
    capacity = event["capacity"]
    if capacity is not None:
        if not isinstance(capacity, int) or capacity <= 0:
            return False, "The event has an invalid capacity. Contact the organizer."
        if event["registered_count"] >= capacity:
            return False, "This event is full."
        return True, f"Open — {capacity - event['registered_count']} seat(s) left"
    return True, "Open — unlimited capacity"


def register_student(event_id):
    """Validate and insert a registration in one SQLite write transaction."""
    user = get_current_student()
    if user is None:
        return False, "Please log in with a student account."
    student_id = user["user_id"]  # Internal ID, not the college USN.
    connection = None
    try:
        connection = get_connection()
        # Obtain a write reservation BEFORE reading seat counts.
        connection.execute("BEGIN IMMEDIATE")
        account = connection.execute(
            "SELECT role FROM users WHERE user_id = ?", (student_id,)
        ).fetchone()
        if account is None or account["role"] != "student":
            connection.rollback()
            return False, "Your account is not an active student account."

        event = connection.execute("""
            SELECT e.*,
                   (SELECT COUNT(*) FROM registrations r
                    WHERE r.event_id = e.event_id) AS registered_count,
                   EXISTS(SELECT 1 FROM registrations r
                          WHERE r.event_id = e.event_id
                          AND r.student_id = ?) AS already_registered
            FROM events e WHERE e.event_id = ?
        """, (student_id, event_id)).fetchone()
        now = datetime.now()
        allowed, message = check_availability(event, now)
        if not allowed:
            connection.rollback()
            return False, message

        connection.execute("""
            INSERT INTO registrations (student_id, event_id, registration_date)
            VALUES (?, ?, ?)
        """, (student_id, event_id, now.strftime("%Y-%m-%d %H:%M:%S")))
        connection.commit()
        return True, f"Successfully registered for {event['event_name']}!"
    except sqlite3.IntegrityError:
        if connection is not None:
            connection.rollback()
        return False, "Registration could not be saved. You may already be registered. Refresh and try again."
    except sqlite3.Error:
        if connection is not None:
            connection.rollback()
        return False, "The database is busy or unavailable. Please try again."
    finally:
        if connection is not None:
            connection.close()


def fetch_my_registrations():
    """Return only the current student's registration history."""
    user = get_current_student()
    if user is None:
        return []
    connection = get_connection()
    try:
        return connection.execute("""
            SELECT e.event_name, e.category, e.date, e.time, e.venue,
                   r.registration_id, r.registration_date, e.status
            FROM registrations r
            JOIN events e ON r.event_id = e.event_id
            WHERE r.student_id = ?
            ORDER BY r.registration_date DESC, r.registration_id DESC
        """, (user["user_id"],)).fetchall()
    finally:
        connection.close()


def resolve_attachment(attachment):
    """Return an existing file inside uploads, or None for unsafe/missing paths."""
    if not attachment:
        return None
    try:
        relative_path = Path(attachment)
        if relative_path.is_absolute():
            return None
        uploads = (BASE_DIR / "uploads").resolve()
        file_path = (BASE_DIR / relative_path).resolve()
        # resolve() also prevents escaping uploads through symbolic links.
        if uploads not in file_path.parents or not file_path.is_file():
            return None
        return file_path
    except (OSError, RuntimeError, ValueError, TypeError):
        return None


def show_event_details(event, key_prefix):
    """Display the complete event information and optional document."""
    st.subheader(event["event_name"])
    st.text(event["description"])
    st.write("Category:", event["category"])
    st.write("Date:", event["date"])
    st.write("Time:", event["time"])
    st.write("Venue:", event["venue"])
    st.write("Organizer:", event["organizer_name"])
    st.write("Registration deadline:", event["deadline"] or "No deadline")
    capacity = event["capacity"]
    if capacity is None:
        st.write("Capacity: Unlimited")
    elif isinstance(capacity, int) and capacity > 0:
        st.write("Maximum capacity:", capacity)
        st.write("Remaining seats:", max(0, capacity - event["registered_count"]))
    else:
        st.write("Capacity: Invalid — contact the organizer")
    st.download_button(
        "Download Event Brochure",
        data=generate_brochure(event),
        file_name=f"event_{event['event_id']}_brochure.pdf",
        mime="application/pdf",
        key=f"{key_prefix}_brochure"
    )

    if event["attachment"]:
        file_path = resolve_attachment(event["attachment"])
        if file_path is None:
            st.warning("The supporting document is unavailable.")
        else:
            try:
                with file_path.open("rb") as file:
                    data = file.read()
                st.download_button("Download supporting document", data=data,
                                   file_name=file_path.name,
                                   key=f"{key_prefix}_download")
            except OSError:
                st.warning("The supporting document could not be opened.")


def show_registration_form(event, user, key_prefix):
    """Show stored account details and ask for registration confirmation."""
    with st.form(key=f"{key_prefix}_form"):
        st.subheader("Confirm your registration")
        st.write("Event:", event["event_name"])
        st.write("Name:", user["name"])
        st.write("College email:", user["email"])
        st.write("USN:", user["student_id"] or "Not provided")
        st.write("Department:", user["department"] or "Not provided")
        st.write("Academic year / semester:", user["year"] or "Not provided")
        if user["contact"]:
            st.write("Contact number:", user["contact"])
        confirmed = st.form_submit_button("Confirm registration")
    if confirmed:
        success, message = register_student(event["event_id"])
        if success:
            st.session_state[f"student_message_{user['user_id']}"] = message
            st.session_state.pop(f"student_selected_{user['user_id']}", None)
            st.rerun()
        else:
            st.error(message)


def show_explore_events(user):
    """Display searchable, filterable published events and registration forms."""
    events = fetch_published_events()
    if not events:
        st.info("No published events are available right now. Check back later!")
        return
    prefix = f"student_{user['user_id']}"
    selected_key = f"student_selected_{user['user_id']}"
    search_col, category_col = st.columns([2, 1])

    categories = sorted({event["category"] for event in events})

    with search_col:
        search = st.text_input(
            "Search events",
            placeholder="Search by event name...",
            key=f"{prefix}_search"
        )

    with category_col:
        category = st.selectbox(
            "Filter by category",
            [None] + categories,
            format_func=lambda value: (
                "All categories" if value is None else value
            ),
            key=f"{prefix}_category"
        )

    filtered = filter_events(events, search, category)
    if not filtered:
        st.info("No events match your search or category.")
        return
    columns = st.columns(2, gap='medium')

    for index, event in enumerate(filtered):
        with columns[index % 2]:
            key_prefix = f"{prefix}_event_{event['event_id']}"
            allowed, message = check_availability(event, datetime.now())
            with st.container(border=True):
                st.subheader(event["event_name"])
                st.write("Category:", event["category"])
                st.write("Date:", event["date"], "| Time:", event["time"])
                st.write("Venue:", event["venue"])
                description = event["description"]
                st.text(description[:160] + ("..." if len(description) > 160 else ""))
                if allowed:
                    st.success(message)
                else:
                    st.info(message)
                with st.expander("View full event details"):
                    show_event_details(event, key_prefix)
                if st.button("Register", type="primary", key=f"{key_prefix}_register", disabled=not allowed):
                    st.session_state[selected_key] = event["event_id"]
                if allowed and st.session_state.get(selected_key) == event["event_id"]:
                    show_registration_form(event, user, key_prefix)



def show_my_registrations():
    """Display the current student's history, including closed events."""
    registrations = fetch_my_registrations()
    if not registrations:
        st.info("You have not registered for any events yet.")
        return
    rows = []
    for registration in registrations:
        rows.append({
            "Event": registration["event_name"],
            "Category": registration["category"],
            "Date": registration["date"],
            "Time": registration["time"],
            "Venue": registration["venue"],
            "Registered on": registration["registration_date"],
            "Status": registration["status"].capitalize(),
        })
    st.dataframe(rows, hide_index=True)

    st.subheader("Registration Confirmations")

    user = get_current_student()

    for registration in registrations:
        with st.container(border=True):
            st.markdown(f"**{registration['event_name']}**")

            st.caption(
                f"Registration ID: {registration['registration_id']}"
            )

            st.download_button(
                "Download Registration Confirmation",
                data=generate_confirmation(user, registration),
                file_name=(
                    f"registration_"
                    f"{registration['registration_id']}.pdf"
                ),
                mime="application/pdf",
                key=f"receipt_{registration['registration_id']}"
            )


def show_student_dashboard():
    """Public entry point called by app.py after authentication."""
    user = get_current_student()
    if user is None:
        st.error("Access denied. Please log in as a student.")
        return
    st.title(f"Welcome back, {user['name'].split()[0]}.")
    st.write(
        "Discover opportunities, participate in events "
        "and manage your campus registrations."
    )

    events = fetch_published_events()
    registrations = fetch_my_registrations()

    available = 0

    for event in events:
        allowed, message = check_availability(
            event, datetime.now()
        )
        if allowed:
            available += 1

    col1, col2, col3 = st.columns(3)

    col1.metric("Published Events", len(events))
    col2.metric("Open for You", available)
    col3.metric("My Registrations", len(registrations))

    st.divider()
    message = st.session_state.pop(f"student_message_{user['user_id']}", None)
    if message:
        st.success(message)
    explore_tab, history_tab = st.tabs(["Explore Events", "My Registrations"])
    try:
        with explore_tab:
            show_explore_events(user)
        with history_tab:
            show_my_registrations()
    except sqlite3.Error:
        st.error("Could not load events or registrations. Please try again.")
