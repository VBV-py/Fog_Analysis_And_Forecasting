"""
Main Entry Point -- Sets up navigation and custom sidebar.
"""

import streamlit as st
import sys
from pathlib import Path

# -- Setup --
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env")

from components.styles import inject_css
from components.auth import _restore_session_from_cookie, _clear_login_session

# -- Page Configuration --
st.set_page_config(
    page_title="Fog Forecasting System",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()

# -- Restore session --
_restore_session_from_cookie()

# -- Init session state --
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
    st.session_state["username"] = None
    st.session_state["name"] = None

# DEFINE PAGES
home_page = st.Page("views/home.py", title="Home", default=True)
dashboard_page = st.Page("views/3_Dashboard.py", title="Dashboard")
predict_page = st.Page("views/4_Predict.py", title="Predict")
auth_page = st.Page("views/auth_page.py", title="Login / Sign Up")

# Initialize navigation but hide default sidebar
pg = st.navigation([home_page, dashboard_page, predict_page, auth_page], position="hidden")


# CUSTOM SIDEBAR

with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 16px 0 8px 0;">
        <h2 style="
            background: linear-gradient(135deg, #6C63FF, #06B6D4);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
            margin: 8px 0 4px 0;
        ">Fog Forecast</h2>
        <p style="color: #64748B; font-size: 0.8rem; margin-top: 0;">
            Day-Ahead Prediction System
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    if st.session_state.get("authenticated", False):
        st.markdown(f"""
        <div class="glass-card" style="padding: 12px 16px; text-align: center; margin-bottom: 12px;">
            <div style="font-size: 0.75rem; color: #64748B; text-transform: uppercase; letter-spacing: 1px;">
                Logged in as
            </div>
            <div style="font-size: 1rem; font-weight: 600; color: #E2E8F0; margin-top: 4px;">
                {st.session_state["name"]}
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Login to access Dashboard & Prediction")

    # Custom Navigation Links
    st.page_link(home_page, label="Home")
    st.page_link(dashboard_page, label="Dashboard")
    st.page_link(predict_page, label="Predict")

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="color: #475569; font-size: 0.75rem; padding: 8px 0;">
        <strong style="color: #64748B;">About</strong><br>
        ML-powered fog prediction using 10 years
        of METAR observations from Delhi NCR.
        <br><br>
        <strong style="color: #64748B;">Model</strong><br>
        Logistic Regression
        <br><br>
        <strong style="color: #64748B;">Dataset</strong><br>
        42,918 observations &middot; DJF 2016&ndash;2026
    </div>
    """, unsafe_allow_html=True)


# RUN SELECTED PAGE

pg.run()
