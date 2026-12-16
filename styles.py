import streamlit as st


def apply_styles():
    """Apply common visual styling to the application."""

    st.markdown("""
    <style>

    .block-container {
        max-width: 1250px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        letter-spacing: -0.025em;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border-radius: 14px;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #DCE3EB;
        border-radius: 12px;
        padding: 18px;
    }

    div[data-testid="stMetricValue"] {
        font-weight: 700;
        color: #14243D;
    }

    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 40px;
    }

    .stDownloadButton > button {
        border-radius: 8px;
        font-weight: 500;
    }

    .stTextInput input {
        border-radius: 8px;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
    }

    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
        padding: 12px 8px;
    }

    .campus-brand {
        color: #2563EB;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        margin-bottom: 8px;
    }

    .campus-hero {
        background: linear-gradient(
            120deg, #14243D, #234D80
        );
        color: white;
        padding: 30px;
        border-radius: 16px;
        margin-bottom: 24px;
    }

    .campus-hero h1 {
        color: white;
        margin: 0 0 10px 0;
    }

    .campus-hero p {
        color: #DBEAFE;
        margin: 0;
        font-size: 16px;
    }

    </style>
    """, unsafe_allow_html=True)


def show_brand():
    st.markdown(
        '<div class="campus-brand">'
        'SMART CAMPUS / STUDENT PORTAL'
        '</div>',
        unsafe_allow_html=True
    )
