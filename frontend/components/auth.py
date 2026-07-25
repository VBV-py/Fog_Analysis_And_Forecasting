"""
Authentication module for the Fog Forecasting app.
Uses Supabase Auth for user storage with cookie-based session persistence.
"""

import streamlit as st
import re
from streamlit_cookies_controller import CookieController
from components.database import get_supabase_client


def _validate_email(email: str) -> bool:
    """Basic email format validation."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def get_cookie_controller():
    if "cookie_controller" not in st.session_state:
        st.session_state["cookie_controller"] = CookieController()
    return st.session_state["cookie_controller"]


def _fetch_profile(client, user_id):
    """Fetch user profile from the public.profiles table."""
    try:
        res = client.table("profiles").select("*").eq("id", user_id).execute()
        if res.data and len(res.data) > 0:
            return res.data[0]
    except Exception as e:
        print(f"Error fetching profile: {e}")
    return None


def _restore_session_from_cookie():
    """
    Attempt to restore a logged-in session from cookies via Supabase Auth.
    """
    if st.session_state.get("authenticated", False):
        return True

    client = get_supabase_client()
    if not client:
        return False

    try:
        controller = get_cookie_controller()
        access_token = controller.get("sb_access_token")
        refresh_token = controller.get("sb_refresh_token")
        
        if access_token and refresh_token:
            # Restore session in Supabase client
            res = client.auth.set_session(access_token, refresh_token)
            if res.user:
                # Update cookies with potentially refreshed tokens
                controller.set("sb_access_token", res.session.access_token, secure=True, same_site='Lax')
                controller.set("sb_refresh_token", res.session.refresh_token, secure=True, same_site='Lax')
                
                # Fetch profile
                profile = _fetch_profile(client, res.user.id)
                
                # Setup session state
                st.session_state["authenticated"] = True
                st.session_state["user_id"] = res.user.id
                st.session_state["email"] = res.user.email
                
                if profile:
                    st.session_state["name"] = profile.get("name", "User")
                    st.session_state["username"] = profile.get("username", res.user.email.split("@")[0])
                else:
                    # Fallback to metadata if profile not created yet
                    st.session_state["name"] = res.user.user_metadata.get("name", "User")
                    st.session_state["username"] = res.user.user_metadata.get("username", res.user.email.split("@")[0])
                
                return True
    except Exception as e:
        print(f"Cookie restore error: {e}")
        # Clear invalid cookies
        try:
            controller.remove("sb_access_token")
            controller.remove("sb_refresh_token")
        except:
            pass
        
    return False


def _set_login_session(session, user, client):
    """Set session state keys for a logged-in user and persist tokens."""
    st.session_state["authenticated"] = True
    st.session_state["user_id"] = user.id
    st.session_state["email"] = user.email
    
    profile = _fetch_profile(client, user.id)
    if profile:
        st.session_state["name"] = profile.get("name", "User")
        st.session_state["username"] = profile.get("username", user.email.split("@")[0])
    else:
        st.session_state["name"] = user.user_metadata.get("name", "User")
        st.session_state["username"] = user.user_metadata.get("username", user.email.split("@")[0])
    
    try:
        controller = get_cookie_controller()
        controller.set("sb_access_token", session.access_token, secure=True, same_site='Lax')
        controller.set("sb_refresh_token", session.refresh_token, secure=True, same_site='Lax')
    except Exception as e:
        print(f"Cookie set error: {e}")


def _clear_login_session():
    """Clear all session state keys on logout and remove cookies."""
    st.session_state["authenticated"] = False
    st.session_state["user_id"] = None
    st.session_state["username"] = None
    st.session_state["name"] = None
    st.session_state["email"] = None
    
    client = get_supabase_client()
    if client:
        try:
            client.auth.sign_out()
        except Exception:
            pass
            
    try:
        controller = get_cookie_controller()
        controller.remove("sb_access_token")
        controller.remove("sb_refresh_token")
    except Exception as e:
        print(f"Cookie remove error: {e}")


def require_auth():
    """
    Gate function -- call at the top of any page that requires authentication.
    Redirects to auth page if not authenticated, returns True if authenticated.
    """
    if not _restore_session_from_cookie():
        st.switch_page("views/auth_page.py")
        st.stop()
    return True
