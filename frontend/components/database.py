"""
Database module — Supabase integration for prediction history persistence.
Falls back to session-only storage if Supabase credentials are not configured.
"""

import streamlit as st
import os
import json
from datetime import datetime

def get_supabase_client():
    """Get Supabase client, authenticated with current session if available."""
    SUPABASE_URL = os.environ.get("SUPABASE_URL")
    SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
    
    if not SUPABASE_URL or not SUPABASE_KEY or "your-project" in SUPABASE_URL:
        return None
    try:
        from supabase import create_client
        client = create_client(SUPABASE_URL, SUPABASE_KEY)
        
        # Try to attach the current authenticated session
        if "cookie_controller" in st.session_state:
            controller = st.session_state["cookie_controller"]
            try:
                access_token = controller.get("sb_access_token")
                refresh_token = controller.get("sb_refresh_token")
                if access_token and refresh_token:
                    client.auth.set_session(access_token, refresh_token)
            except Exception:
                pass
                
        return client
    except Exception:
        return None


def save_prediction(user_id: str, input_features: dict, model_used: str,
                    prediction: int, probability: float, fog_class: str):
    """
    Save a prediction to the database.
    Falls back to session state if Supabase is unavailable.
    """
    record = {
        "user_id": user_id,
        "input_features": input_features,
        "model_used": model_used,
        "prediction": prediction,
        "probability": probability,
        "fog_class": fog_class,
        "created_at": datetime.now().isoformat(),
    }

    client = get_supabase_client()
    if client:
        try:
            client.table("predictions").insert({
                "user_id": user_id,
                "input_features": json.dumps(input_features),
                "model_used": model_used,
                "prediction": prediction,
                "probability": probability,
                "fog_class": fog_class,
            }).execute()
            return True
        except Exception as e:
            st.warning(f"Could not save to database: {e}. Saving locally.")

    # Fallback: save to session state
    if "db_predictions" not in st.session_state:
        st.session_state["db_predictions"] = []
    st.session_state["db_predictions"].append(record)
    return True


def get_predictions(user_id: str, limit: int = 50) -> list:
    """
    Retrieve prediction history for a user.
    Falls back to session state if Supabase is unavailable.
    """
    client = get_supabase_client()
    if client:
        try:
            response = (
                client.table("predictions")
                .select("*")
                .eq("user_id", user_id)
                .order("created_at", desc=True)
                .limit(limit)
                .execute()
            )
            return response.data
        except Exception:
            pass

    # Fallback: return from session state
    records = st.session_state.get("db_predictions", [])
    user_records = [r for r in records if r.get("user_id") == user_id]
    return sorted(user_records, key=lambda x: x.get("created_at", ""), reverse=True)[:limit]
