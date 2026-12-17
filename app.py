import streamlit as st

from events import seed_events
from auth import show_auth, logout
from student import show_student_dashboard
from organizer import show_organizer_dashboard
from styles import apply_styles, show_brand


st.set_page_config(
    page_title="Smart Campus | Student Portal",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

seed_events()
apply_styles()

if "user" not in st.session_state:
    st.session_state["user"] = None


def show_landing_page():

    show_brand()

    st.markdown("""
    <div class="campus-hero">
        <h1>Your campus. Your opportunities.</h1>
        <p>Discover events, participate in activities
        and make the most of campus life.</p>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1, 1], gap="large")

    with left:

        st.header("Beyond the classroom")

        with st.container(border=True):
            st.subheader("Discover")
            st.write(
                "Explore technical workshops, cultural "
                "festivals, competitions and sporting events."
            )

        with st.container(border=True):
            st.subheader("Participate")
            st.write(
                "Register for events using your student "
                "profile without repeatedly filling forms."
            )

        with st.container(border=True):
            st.subheader("Stay organized")
            st.write(
                "Track registrations and download "
                "event brochures and confirmations."
            )

    with right:
        with st.container(border=True):
            show_auth()

    st.divider()
    st.caption(
        "Smart Campus | Student Event Management System"
        " | Academic Project"
    )


def show_sidebar(user):

    with st.sidebar:

        st.title("Smart Campus")
        st.caption("STUDENT PORTAL")

        st.divider()

        st.subheader(user["name"])
        st.caption("Student account")

        st.write("**USN:**", user["student_id"])
        st.write("**Department:**", user["department"])
        st.write("**Year / Semester:**", user["year"])

        st.divider()

        if st.button("Log out", use_container_width=True):
            logout()

        st.divider()

        st.caption("Smart Campus")
        st.caption("Campus Event Management System")


def main():

    user = st.session_state["user"]

    if user is None:
        show_landing_page()

    elif user["role"] == "student":
        show_sidebar(user)
        show_brand()
        show_student_dashboard()

    elif user["role"] == "organizer":

        with st.sidebar:
            st.title("Smart Campus")
            st.caption("ORGANIZER PORTAL")
            st.divider()
            st.subheader(user["name"])
            st.caption("Organizer account")
            st.divider()

            if st.button("Log out", width="stretch"):
                logout()

        show_brand()
        show_organizer_dashboard()

    else:
        st.session_state["user"] = None
        st.rerun()


if __name__ == "__main__":
    main()
