"""
Predict -- Fog prediction page with weather input form and ML model inference.
Auth-protected page.
"""

import streamlit as st
import pandas as pd
import numpy as np
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from components.styles import inject_css, section_divider, footer
from components.auth import require_auth
from components.prediction import (
    compute_derived_features,
    build_feature_vector,
    predict_fog,
    get_available_models,
    load_metadata,
)
from components.database import save_prediction

# -- Page Config --
inject_css()

# ── Auth Gate ──
require_auth()

# ── Initialize prediction history ──
if "prediction_history" not in st.session_state:
    st.session_state["prediction_history"] = []


# HEADER

st.markdown("""
<div style="padding: 8px 0 16px 0;">
    <div class="gradient-title" style="font-size: 2rem;">Fog Prediction Tool</div>
    <p class="gradient-subtitle" style="font-size: 1rem;">
        Enter current weather conditions to predict fog probability 24 hours ahead using Logistic Regression.
    </p>
</div>
""", unsafe_allow_html=True)

# MODEL INFO (Fixed to Logistic Regression)


selected_model = "Logistic Regression"
metadata = load_metadata()

model_info = metadata["models"].get(selected_model, {})
st.markdown(f"""
<div class="glass-card" style="padding: 12px 16px;">
    <div style="display: flex; gap: 24px; align-items: center;">
        <div>
            <span style="color: #64748B; font-size: 0.75rem; text-transform: uppercase;">Active Model</span><br>
            <span style="color: #E2E8F0; font-weight: 700; font-size: 1.2rem;">{selected_model}</span>
        </div>
        <div>
            <span style="color: #64748B; font-size: 0.75rem; text-transform: uppercase;">F1 Score</span><br>
            <span style="color: #6C63FF; font-weight: 700; font-size: 1.2rem;">{model_info.get('val_f1', 'N/A')}</span>
        </div>
        <div>
            <span style="color: #64748B; font-size: 0.75rem; text-transform: uppercase;">ROC-AUC</span><br>
            <span style="color: #06B6D4; font-weight: 700; font-size: 1.2rem;">{model_info.get('val_roc_auc', 'N/A')}</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

section_divider()


# WEATHER INPUT FORM

st.markdown('<div class="section-header">Current Weather Conditions</div>', unsafe_allow_html=True)

st.markdown("""
<div class="chart-container">
    <div class="chart-caption">
        Enter the 8 base weather observations. Derived features (DPD, RH, VPD, wind vectors, temporal encoding)
        are auto-computed. Use "Sample Data" to fill with typical fog-prone conditions.
    </div>
</div>
""", unsafe_allow_html=True)

# Sample data button
col_sample, col_clear = st.columns([1, 1])
with col_sample:
    if st.button("Fill Sample Data (Fog-Prone)", width="stretch"):
        st.session_state["sample_temp"] = 8.0
        st.session_state["sample_dewpoint"] = 7.0
        st.session_state["sample_wind_speed"] = 2.0
        st.session_state["sample_wind_dir"] = 270.0
        st.session_state["sample_qnh"] = 1019.0
        st.session_state["sample_cloud_cover"] = 7
        st.session_state["sample_cloud_base"] = 300
        st.session_state["sample_precip"] = False
        st.rerun()

with col_clear:
    if st.button("Clear Inputs", width="stretch"):
        for key in list(st.session_state.keys()):
            if key.startswith("sample_"):
                del st.session_state[key]
        st.rerun()

st.markdown("")

# ── Base Weather Inputs ──
row1_c1, row1_c2, row1_c3, row1_c4 = st.columns(4)

with row1_c1:
    temperature = st.number_input(
        "Temperature (°C)",
        min_value=-10.0, max_value=45.0,
        value=st.session_state.get("sample_temp", 12.0),
        step=0.5,
        help="Current air temperature in degrees Celsius.",
    )

with row1_c2:
    dewpoint = st.number_input(
        "Dewpoint (°C)",
        min_value=-15.0, max_value=35.0,
        value=st.session_state.get("sample_dewpoint", 10.0),
        step=0.5,
        help="Current dew point temperature. Closer to temperature = higher fog risk.",
    )

with row1_c3:
    wind_speed = st.number_input(
        "Wind Speed (kt)",
        min_value=0.0, max_value=50.0,
        value=st.session_state.get("sample_wind_speed", 3.0),
        step=0.5,
        help="Surface wind speed in knots. Calm winds (< 5 kt) favor fog.",
    )

with row1_c4:
    wind_direction = st.number_input(
        "Wind Direction (°)",
        min_value=0.0, max_value=360.0,
        value=st.session_state.get("sample_wind_dir", 180.0),
        step=10.0,
        help="Wind direction in degrees (0=N, 90=E, 180=S, 270=W).",
    )

row2_c1, row2_c2, row2_c3, row2_c4 = st.columns(4)

with row2_c1:
    qnh = st.number_input(
        "QNH Pressure (hPa)",
        min_value=980.0, max_value=1050.0,
        value=st.session_state.get("sample_qnh", 1018.0),
        step=0.5,
        help="Atmospheric pressure (altimeter setting) in hectopascals.",
    )

with row2_c2:
    cloud_cover = st.slider(
        "Cloud Cover (oktas)",
        min_value=0, max_value=8,
        value=st.session_state.get("sample_cloud_cover", 5),
        help="0 = clear sky, 8 = overcast. High cover + calm wind = fog risk.",
    )

with row2_c3:
    cloud_base = st.number_input(
        "Cloud Base (ft)",
        min_value=0, max_value=30000,
        value=st.session_state.get("sample_cloud_base", 1500),
        step=100,
        help="Lowest cloud base in feet. Low bases indicate moisture near surface.",
    )

with row2_c4:
    precip_flag = st.toggle(
        "Recent Precipitation",
        value=st.session_state.get("sample_precip", False),
        help="Was there rain/drizzle in the past few hours? Ground moisture aids fog.",
    )

# ── Auto-Computed Derived Features ──
section_divider()
st.markdown('<div class="section-header">Auto-Computed Features</div>', unsafe_allow_html=True)

# Current time for temporal features
now = datetime.now()
current_hour = now.hour
if now.month == 12:
    day_of_winter = now.day
elif now.month == 1:
    day_of_winter = 31 + now.day
elif now.month == 2:
    day_of_winter = 62 + now.day
else:
    day_of_winter = 45  # Default to mid-season

derived = compute_derived_features(
    temperature=temperature,
    dewpoint=dewpoint,
    wind_speed=wind_speed,
    wind_direction=wind_direction,
    hour=current_hour,
    day_of_winter=day_of_winter,
)

der_c1, der_c2, der_c3, der_c4, der_c5 = st.columns(5)
with der_c1:
    st.metric("DPD", f"{derived['dewpoint_depression']:.1f}°C")
with der_c2:
    st.metric("RH", f"{derived['relative_humidity']:.1f}%")
with der_c3:
    st.metric("VPD", f"{derived['vpd']:.2f} hPa")
with der_c4:
    st.metric("Wind U", f"{derived['wind_u']:.2f}")
with der_c5:
    st.metric("Wind V", f"{derived['wind_v']:.2f}")

# ── Trend / Lag Features ──
section_divider()

with st.expander("Trend & Lag Features (Advanced - defaults to neutral conditions)", expanded=False):
    st.markdown("""
    <div class="chart-caption">
        These features capture how weather has been changing over the past 3-24 hours.
        Default values represent typical neutral conditions. Adjust for more accurate predictions.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**Temperature Changes**")
    tr1, tr2, tr3, tr4 = st.columns(4)
    with tr1:
        temp_change_3h = st.number_input("dT 3h (°C)", value=0.0, step=0.5, key="tc3")
    with tr2:
        temp_change_6h = st.number_input("dT 6h (°C)", value=-1.0, step=0.5, key="tc6")
    with tr3:
        temp_change_12h = st.number_input("dT 12h (°C)", value=-3.0, step=0.5, key="tc12")
    with tr4:
        temp_change_24h = st.number_input("dT 24h (°C)", value=-1.0, step=0.5, key="tc24")

    st.markdown("**Dewpoint Changes**")
    dr1, dr2, dr3, dr4 = st.columns(4)
    with dr1:
        dp_change_3h = st.number_input("dTd 3h (°C)", value=0.0, step=0.5, key="dc3")
    with dr2:
        dp_change_6h = st.number_input("dTd 6h (°C)", value=0.0, step=0.5, key="dc6")
    with dr3:
        dp_change_12h = st.number_input("dTd 12h (°C)", value=0.5, step=0.5, key="dc12")
    with dr4:
        dp_change_24h = st.number_input("dTd 24h (°C)", value=0.0, step=0.5, key="dc24")

    st.markdown("**Pressure Changes**")
    pr1, pr2, pr3, pr4 = st.columns(4)
    with pr1:
        pres_change_3h = st.number_input("dP 3h (hPa)", value=0.0, step=0.5, key="pc3")
    with pr2:
        pres_change_6h = st.number_input("dP 6h (hPa)", value=0.5, step=0.5, key="pc6")
    with pr3:
        pres_change_12h = st.number_input("dP 12h (hPa)", value=1.0, step=0.5, key="pc12")
    with pr4:
        pres_change_24h = st.number_input("dP 24h (hPa)", value=1.0, step=0.5, key="pc24")

    st.markdown("**Other Lags & Rolling Stats**")
    ol1, ol2, ol3, ol4 = st.columns(4)
    with ol1:
        vis_lag_24h = st.number_input("Vis Lag 24h (m)", value=2000.0, step=100.0, key="vl24")
    with ol2:
        temp_max_12h = st.number_input("Temp Max 12h (°C)", value=temperature + 5.0, step=0.5, key="tm12")
    with ol3:
        ws_min_12h = st.number_input("Wind Min 12h (kt)", value=max(0.0, wind_speed - 2.0), step=0.5, key="wm12")
    with ol4:
        cc_mean_12h = st.number_input("Cloud Mean 12h", value=float(cloud_cover), step=0.5, key="cm12")

# PREDICT BUTTON

section_divider()

st.markdown("")
predict_clicked = st.button("Predict Fog - 24 Hours Ahead", width="stretch", type="primary")

if predict_clicked:
    raw_inputs = {
        "wind_speed": wind_speed,
        "qnh": qnh,
        "cloud_cover": cloud_cover,
        "lowest_cloud_base_ft": cloud_base,
        "precip_flag": int(precip_flag),
    }

    trend_inputs = {
        "temp_change_3h": temp_change_3h,
        "temp_change_6h": temp_change_6h,
        "temp_change_12h": temp_change_12h,
        "temp_change_24h": temp_change_24h,
        "dewpoint_change_3h": dp_change_3h,
        "dewpoint_change_6h": dp_change_6h,
        "dewpoint_change_12h": dp_change_12h,
        "dewpoint_change_24h": dp_change_24h,
        "pressure_change_3h": pres_change_3h,
        "pressure_change_6h": pres_change_6h,
        "pressure_change_12h": pres_change_12h,
        "pressure_change_24h": pres_change_24h,
        "visibility_lag_24h": vis_lag_24h,
        "temp_max_12h": temp_max_12h,
        "wind_speed_min_12h": ws_min_12h,
        "cloud_cover_mean_12h": cc_mean_12h,
    }

    feature_vector = build_feature_vector(raw_inputs, derived, trend_inputs)

    with st.spinner("Running model inference..."):
        try:
            result = predict_fog(selected_model, feature_vector)
        except Exception as e:
            st.error(f"Prediction failed: {e}")
            st.stop()

    prob = result["probability"]
    fog_class = result["fog_class"]
    prediction = result["prediction"]

    if prob < 0.3:
        result_class = "result-nofog"
        prob_color = "#22C55E"
    elif prob < 0.5:
        result_class = "result-nofog"
        prob_color = "#EAB308"
    elif prob < 0.7:
        result_class = "result-fog"
        prob_color = "#F97316"
    else:
        result_class = "result-fog"
        prob_color = "#EF4444"

    st.markdown("")

    st.markdown(f"""
    <div class="{result_class}">
        <div style="font-size: 3rem; font-weight: 800; color: {prob_color};">
            {prob * 100:.1f}%
        </div>
        <div style="font-size: 1rem; color: #94A3B8; margin-bottom: 16px; text-transform: uppercase; letter-spacing: 2px;">
            Fog Probability
        </div>
        <div style="font-size: 1.5rem; font-weight: 700; color: #E2E8F0; margin-bottom: 8px;">
            {'FOG LIKELY' if prediction == 1 else 'NO FOG EXPECTED'}
        </div>
        <div style="font-size: 1rem; color: #94A3B8;">
            Severity: <strong style="color: {prob_color};">{fog_class}</strong> &middot;
            Model: <strong>{selected_model}</strong>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")
    st.progress(min(prob, 1.0))

    st.markdown("")
    st.markdown('<div class="section-header">Key Contributing Factors</div>', unsafe_allow_html=True)

    cf1, cf2, cf3 = st.columns(3)
    with cf1:
        dpd_status = "Very Low" if derived['dewpoint_depression'] < 2 else ("Low" if derived['dewpoint_depression'] < 4 else "Normal")
        st.markdown(f"""
        <div class="glass-card" style="text-align: center;">
            <div style="color: #E2E8F0; font-weight: 600;">Dew Point Depression</div>
            <div style="font-size: 1.5rem; font-weight: 700; color: {prob_color};">{derived['dewpoint_depression']:.1f}°C</div>
            <div style="color: #94A3B8; font-size: 0.8rem;">{dpd_status}</div>
        </div>
        """, unsafe_allow_html=True)

    with cf2:
        ws_status = "Calm" if wind_speed < 3 else ("Light" if wind_speed < 7 else "Breezy")
        st.markdown(f"""
        <div class="glass-card" style="text-align: center;">
            <div style="color: #E2E8F0; font-weight: 600;">Wind Speed</div>
            <div style="font-size: 1.5rem; font-weight: 700; color: {prob_color};">{wind_speed:.1f} kt</div>
            <div style="color: #94A3B8; font-size: 0.8rem;">{ws_status}</div>
        </div>
        """, unsafe_allow_html=True)

    with cf3:
        rh_status = "Very High" if derived['relative_humidity'] > 95 else ("High" if derived['relative_humidity'] > 85 else "Normal")
        st.markdown(f"""
        <div class="glass-card" style="text-align: center;">
            <div style="color: #E2E8F0; font-weight: 600;">Relative Humidity</div>
            <div style="font-size: 1.5rem; font-weight: 700; color: {prob_color};">{derived['relative_humidity']:.1f}%</div>
            <div style="color: #94A3B8; font-size: 0.8rem;">{rh_status}</div>
        </div>
        """, unsafe_allow_html=True)

    # Save to history
    save_prediction(
        st.session_state.get("user_id", "anonymous"),
        raw_inputs,
        selected_model,
        prediction,
        prob,
        fog_class
    )
    
    st.session_state["prediction_history"].append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "model": selected_model,
        "probability": f"{prob:.4f}",
        "prediction": "Fog" if prediction == 1 else "No Fog",
        "fog_class": fog_class,
        "temperature": temperature,
        "dewpoint": dewpoint,
        "wind_speed": wind_speed,
    })

if st.session_state["prediction_history"]:
    section_divider()
    st.markdown('<div class="section-header">Prediction History (This Session)</div>', unsafe_allow_html=True)

    history_df = pd.DataFrame(st.session_state["prediction_history"][::-1])
    st.dataframe(
        history_df,
        width="stretch",
        hide_index=True,
        column_config={
            "timestamp": st.column_config.TextColumn("Timestamp"),
            "model": st.column_config.TextColumn("Model"),
            "probability": st.column_config.TextColumn("Probability"),
            "prediction": st.column_config.TextColumn("Result"),
            "fog_class": st.column_config.TextColumn("Severity"),
            "temperature": st.column_config.NumberColumn("Temp (°C)", format="%.1f"),
            "dewpoint": st.column_config.NumberColumn("Dewpoint (°C)", format="%.1f"),
            "wind_speed": st.column_config.NumberColumn("Wind (kt)", format="%.1f"),
        },
    )

    if st.button("Clear History"):
        st.session_state["prediction_history"] = []
        st.rerun()

footer()
