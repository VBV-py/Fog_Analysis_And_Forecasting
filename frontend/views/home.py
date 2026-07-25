"""
Home -- Main landing page content.
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from components.styles import metric_card, model_card, section_divider, footer
from components.auth import _clear_login_session


# TOP BAR: Auth buttons at top-right

if st.session_state.get("authenticated", False):
    top_left, top_right = st.columns([5, 1])
    with top_right:
        st.markdown(f"""
        <div style="text-align: right; padding: 4px 0; font-size: 0.85rem; color: #94A3B8;">
            {st.session_state['name']}
        </div>
        """, unsafe_allow_html=True)
        if st.button("Logout", width="stretch", key="top_logout"):
            _clear_login_session()
            st.rerun()
else:
    top_left, btn_auth = st.columns([6, 1])
    with btn_auth:
        st.page_link("views/auth_page.py", label="Login / Sign Up", width="stretch")


# HERO SECTION

st.markdown("""
<div style="padding: 24px 0 32px 0;">
    <div class="gradient-title" style="font-size: 2.5rem; text-align: left;">
        Day-Ahead Fog Forecasting System
    </div>
    <p class="gradient-subtitle" style="font-size: 1.2rem; text-align: left; max-width: 800px; margin-top: 16px;">
        Predicting winter fog in Delhi NCR 24 hours in advance using 
        Logistic Regression on a decade of METAR meteorological observations.
    </p>
</div>
""", unsafe_allow_html=True)

# -- Key Metrics --
m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(metric_card("10 Years", "Data Scope (2016-2026)"), unsafe_allow_html=True)
with m2:
    st.markdown(metric_card("42,918", "Hourly Observations"), unsafe_allow_html=True)
with m3:
    st.markdown(metric_card("30", "Engineered Features"), unsafe_allow_html=True)
with m4:
    st.markdown(metric_card("86.8%", "Model F1 Score"), unsafe_allow_html=True)

section_divider()

# -- Problem Statement --
st.markdown('<div class="section-header">The Problem: Winter Fog -- A Critical Hazard</div>', unsafe_allow_html=True)

c1, c2 = st.columns([1, 1])
with c1:
    st.markdown("""
    <div class="glass-card" style="min-height: 250px;">
        <h3 style="color: #E2E8F0; margin-top: 0;">Impact in Delhi NCR</h3>
        <p style="color: #94A3B8; font-size: 1rem; line-height: 1.6;">
            Every winter (December-February), dense fog severely disrupts life across Delhi NCR. 
            At Indira Gandhi International Airport (VIDP), visibility can drop below 50 meters, causing:
        </p>
        <ul style="color: #94A3B8; font-size: 0.95rem; line-height: 1.6;">
            <li>Hundreds of delayed or cancelled flights</li>
            <li>Significant economic losses for airlines</li>
            <li>Stranded passengers and logistical bottlenecks</li>
            <li>Increased risk of surface transport accidents</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="glass-card" style="min-height: 250px;">
        <h3 style="color: #E2E8F0; margin-top: 0;">The Solution: Machine Learning</h3>
        <p style="color: #94A3B8; font-size: 1rem; line-height: 1.6;">
            Traditional physical weather models struggle with the localized micro-physics of fog. 
            By leveraging <strong>10 years of historical data</strong> and machine learning, we can uncover complex non-linear patterns.
        </p>
        <p style="color: #94A3B8; font-size: 1rem; line-height: 1.6;">
            Our Logistic Regression model successfully predicts fog events up to <strong>24 hours in advance</strong>, providing crucial lead time for aviation planning.
        </p>
    </div>
    """, unsafe_allow_html=True)

section_divider()

# -- Model Performance --
st.markdown('<div class="section-header">Model Performance</div>', unsafe_allow_html=True)
st.markdown("""
<p style="color: #94A3B8; font-size: 1rem;">
    The system utilizes multiple machine learning models trained on 10 years of METAR data. 
    Below is the cross-validation performance comparison of all models:
</p>
""", unsafe_allow_html=True)

from components.prediction import load_metadata
meta = load_metadata()

if meta and "models" in meta:
    models_dict = meta["models"]
    cols = st.columns(4)
    for idx, (model_name, metrics) in enumerate(models_dict.items()):
        f1_str = str(metrics.get("val_f1", 0))
        roc_str = str(metrics.get("val_roc_auc", 0))
        with cols[idx % 4]:
            st.markdown(model_card(model_name, f1_str, roc_str, ""), unsafe_allow_html=True)
else:
    # Fallback if metadata isn't found
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(model_card("Logistic Regression", "0.8686", "0.9336", ""), unsafe_allow_html=True)
    with col2:
        st.markdown(model_card("XGBoost", "0.8649", "0.9296", ""), unsafe_allow_html=True)
    with col3:
        st.markdown(model_card("Transformer", "0.8672", "0.9314", ""), unsafe_allow_html=True)
    with col4:
        st.markdown(model_card("LSTM", "0.8621", "0.9241", ""), unsafe_allow_html=True)

section_divider()

# -- Features --
st.markdown('<div class="section-header">Feature Categories</div>', unsafe_allow_html=True)

fc1, fc2, fc3 = st.columns(3)

with fc1:
    st.markdown("""
    <div class="glass-card" style="min-height: 200px;">
        <div style="font-size: 1rem; font-weight: 700; color: #E2E8F0; margin-bottom: 8px;">Thermodynamic</div>
        <ul style="color: #94A3B8; font-size: 0.8rem; line-height: 1.8; padding-left: 16px;">
            <li>Dew Point Depression</li>
            <li>Relative Humidity</li>
            <li>Vapor Pressure Deficit (VPD)</li>
            <li>Temperature & Dewpoint</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with fc2:
    st.markdown("""
    <div class="glass-card" style="min-height: 200px;">
        <div style="font-size: 1rem; font-weight: 700; color: #E2E8F0; margin-bottom: 8px;">Kinematic & Temporal</div>
        <ul style="color: #94A3B8; font-size: 0.8rem; line-height: 1.8; padding-left: 16px;">
            <li>Wind U and V components</li>
            <li>Wind Speed (knots)</li>
            <li>Cyclical Hour (Sin/Cos)</li>
            <li>Day of Winter Season</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with fc3:
    st.markdown("""
    <div class="glass-card" style="min-height: 200px;">
        <div style="font-size: 1rem; font-weight: 700; color: #E2E8F0; margin-bottom: 8px;">Trend & Lag</div>
        <ul style="color: #94A3B8; font-size: 0.8rem; line-height: 1.8; padding-left: 16px;">
            <li>Temp/Dew/Pressure Changes (3h-24h)</li>
            <li>Max/Min values over 12h windows</li>
            <li>Visibility Lag (t-24)</li>
            <li>Mean Cloud Cover</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

# -- Quick Links --
section_divider()
st.markdown('<div class="section-header">Explore</div>', unsafe_allow_html=True)
ql1, ql2 = st.columns(2)
with ql1:
    st.page_link("views/3_Dashboard.py", label="Open Interactive Dashboard", width="stretch")
with ql2:
    st.page_link("views/4_Predict.py", label="Make a Fog Prediction", width="stretch")

footer()
