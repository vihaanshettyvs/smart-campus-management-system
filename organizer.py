import csv
from io import StringIO

import streamlit as st
from database import get_connection


def get_current_organizer():
    user = st.session_state.get("user")

    if not isinstance(user, dict):
        return None

    if user.get("role") != "organizer":
        return None

    if not isinstance(user.get("user_id"), int):
        return None

    return user


def fetch_events():
    user = get_current_organizer()

    if user is None:
        return []

    conn = get_connection()

    try:
        return conn.execute("""
            SELECT e.event_id, e.event_name, e.date,
                   e.capacity,
                   COUNT(r.registration_id) AS registered_count
            FROM events e
            LEFT JOIN registrations r
                ON e.event_id = r.event_id
            WHERE e.organizer_id = ?
            GROUP BY e.event_id
            ORDER BY e.date, e.event_name
        """, (user["user_id"],)).fetchall()

    finally:
        conn.close()


def fetch_registrations(event_id=None):
    user = get_current_organizer()

    if user is None:
        return []

    conn = get_connection()

    try:
        query = """
            SELECT e.event_name AS Event,
                   u.name AS Name,
                   u.student_id AS USN,
                   u.email AS Email,
                   u.department AS Department,
                   u.year AS Year,
                   r.registration_date AS Registered_On
            FROM registrations r
            JOIN users u ON r.student_id = u.user_id
            JOIN events e ON r.event_id = e.event_id
            WHERE e.organizer_id = ?
        """

        params = [user["user_id"]]

        if event_id is not None:
            query += " AND e.event_id = ?"
            params.append(event_id)

        query += " ORDER BY e.event_name, u.name"

        return [
            dict(row)
            for row in conn.execute(query, params).fetchall()
        ]

    finally:
        conn.close()


def safe_csv_value(value):
    if value is None:
        return ""

    value = str(value)

    if value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value

    return value


def generate_csv(rows):
    buffer = StringIO()

    fields = [
        "Event", "Name", "USN", "Email",
        "Department", "Year", "Registered_On"
    ]

    writer = csv.DictWriter(buffer, fieldnames=fields)
    writer.writeheader()

    for row in rows:
        writer.writerow({
            field: safe_csv_value(row.get(field))
            for field in fields
        })

    return buffer.getvalue().encode("utf-8-sig")


def show_organizer_dashboard():
    user = get_current_organizer()

    if user is None:
        st.error("Access denied.")
        return

    st.title("Organizer Reports")
    st.write("View and export campus event registrations.")

    events = fetch_events()

    if not events:
        st.info("No events available.")
        return

    total = sum(event["registered_count"] for event in events)

    col1, col2 = st.columns(2)
    col1.metric("Total Events", len(events))
    col2.metric("Total Registrations", total)

    st.divider()

    st.subheader("Event Registration Summary")

    summary = [
        {
            "Event": event["event_name"],
            "Date": event["date"],
            "Capacity": event["capacity"],
            "Registrations": event["registered_count"]
        }
        for event in events
    ]

    st.dataframe(summary, hide_index=True)

    st.divider()

    st.subheader("Event-wise Registrations")

    event_map = {
        event["event_id"]: event
        for event in events
    }

    selected_id = st.selectbox(
        "Select an event",
        options=list(event_map),
        format_func=lambda event_id:
            event_map[event_id]["event_name"]
    )

    selected = event_map[selected_id]
    rows = fetch_registrations(selected_id)

    col1, col2, col3 = st.columns(3)

    col1.metric("Registered Students", len(rows))

    capacity = selected["capacity"]

    col2.metric(
        "Capacity",
        capacity if capacity is not None else "Unlimited"
    )

    col3.metric(
        "Available Seats",
        max(0, capacity - len(rows))
        if capacity is not None else "Unlimited"
    )

    if rows:
        st.dataframe(rows, hide_index=True)
    else:
        st.info("No students have registered for this event.")

    st.download_button(
        "Download Event Registrations (CSV)",
        data=generate_csv(rows),
        file_name=f"event_{selected_id}_registrations.csv",
        mime="text/csv",
        type="primary",
        key="event_csv"
    )

    st.divider()

    st.subheader("Consolidated Report")

    st.write("Download registrations across all your events.")

    all_rows = fetch_registrations()

    st.download_button(
        "Download All Registrations (CSV)",
        data=generate_csv(all_rows),
        file_name="all_event_registrations.csv",
        mime="text/csv",
        key="all_csv"
    )
