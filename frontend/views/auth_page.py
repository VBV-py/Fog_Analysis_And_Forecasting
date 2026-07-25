"""
Authentication Page -- Combined Login and Signup.
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from components.styles import footer
from components.auth import (
    _validate_email, _set_login_session, _restore_session_from_cookie
)
from components.database import get_supabase_client

# -- Already logged in? Redirect --
_restore_session_from_cookie()
if st.session_state.get("authenticated", False):
    st.success(f"You are already logged in as {st.session_state.get('name', 'User')}.")
    st.page_link("app.py", label="Go to Home", width="stretch")
    st.stop()

# -- Header --
st.markdown("""
<div style="text-align: center; padding: 40px 0 24px 0;">
    <div class="gradient-title" style="font-size: 2rem;">Welcome</div>
    <p class="gradient-subtitle" style="font-size: 1rem;">
        Sign in or create an account to access the Dashboard and Prediction tools.
    </p>
</div>
""", unsafe_allow_html=True)

# -- Check DB --
client = get_supabase_client()
if not client:
    st.error("Database connection missing. Please set SUPABASE_URL and SUPABASE_KEY in the .env file.")
    st.stop()

col_spacer_l, col_main, col_spacer_r = st.columns([1, 2, 1])

with col_main:
    tab_login, tab_signup = st.tabs(["Login", "Sign Up"])

    # -- Login Tab --
    with tab_login:
        with st.form("login_form", clear_on_submit=False):
            login_email = st.text_input("Email", placeholder="Enter your email")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button("Sign In", width="stretch")

            if submitted:
                if not login_email or not password:
                    st.error("Please enter both email and password.")
                else:
                    try:
                        res = client.auth.sign_in_with_password({"email": login_email, "password": password})
                        if res.session and res.user:
                            _set_login_session(res.session, res.user, client)
                            st.success(f"Welcome, {st.session_state.get('name', 'User')}!")
                            st.switch_page("views/home.py")
                        else:
                            st.error("Login failed. Please check your credentials.")
                    except Exception as e:
                        msg = getattr(e, 'message', str(e))
                        if "Invalid login credentials" in msg:
                            st.error("Invalid email or password.")
                        else:
                            st.error(f"Login error: {msg}")

    # -- Signup Tab --
    with tab_signup:
        with st.form("signup_form", clear_on_submit=True):
            new_name = st.text_input("Full Name", placeholder="Your full name")
            new_email = st.text_input("Email", placeholder="your@email.com")
            new_username = st.text_input("Choose Username", placeholder="Pick a username")
            new_password = st.text_input("Choose Password", type="password", placeholder="Min 6 characters")
            new_password2 = st.text_input("Confirm Password", type="password", placeholder="Re-enter password")
            signed_up = st.form_submit_button("Create Account", width="stretch")

            if signed_up:
                if not all([new_name, new_email, new_username, new_password, new_password2]):
                    st.error("Please fill in all fields.")
                elif not _validate_email(new_email):
                    st.error("Please enter a valid email address.")
                elif len(new_password) < 6:
                    st.error("Password must be at least 6 characters.")
                elif new_password != new_password2:
                    st.error("Passwords do not match.")
                else:
                    try:
                        res = client.auth.sign_up({
                            "email": new_email,
                            "password": new_password,
                            "options": {
                                "data": {
                                    "name": new_name,
                                    "username": new_username
                                }
                            }
                        })
                        if res.user:
                            # Insert into profiles table
                            try:
                                client.table("profiles").insert({
                                    "id": res.user.id,
                                    "name": new_name,
                                    "username": new_username
                                }).execute()
                            except Exception as db_err:
                                print(f"Error creating profile: {db_err}")
                                
                            if res.session is None:
                                st.success("Account created! Please check your email to verify your account before logging in.")
                            else:
                                st.success("Account created successfully! You can now sign in using the Login tab.")
                        else:
                            st.error("Signup failed.")
                    except Exception as e:
                        msg = getattr(e, 'message', str(e))
                        st.error(f"Signup error: {msg}")

footer()
