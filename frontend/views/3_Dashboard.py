"""
Dashboard -- Interactive EDA charts with live filters.
Auth-protected page.
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from components.styles import inject_css, metric_card, section_divider, footer
from components.auth import require_auth
from components.charts import (
    plot_fog_class_distribution,
    plot_fog_class_log_scale,
    plot_visibility_timeline,
    plot_correlation_heatmap,
    plot_correlation_with_fog,
    plot_feature_distributions,
    plot_boxplots,
    plot_diurnal_fog_cycle,
    plot_monthly_fog,
    plot_seasonal_fog,
    plot_hour_month_heatmap,
    plot_visibility_by_hour,
    plot_dpd_by_severity,
    plot_temp_by_severity,
    plot_pressure_vs_visibility,
    plot_temp_change_vs_visibility,
    plot_wind_rose,
)

# -- Page Config --
inject_css()

# -- Auth Gate --
require_auth()


@st.cache_data
def load_dataset():
    df_path = Path(__file__).resolve().parent.parent.parent / "dataset" / "02_features.csv"
    if not df_path.exists():
        return None
    df = pd.read_csv(df_path)
    if 'datetime' in df.columns:
        df['datetime'] = pd.to_datetime(df['datetime'])
    return df


st.markdown("""
<div style="padding: 8px 0 16px 0;">
    <div class="gradient-title" style="font-size: 2rem;">Interactive Analytics Dashboard</div>
    <p class="gradient-subtitle" style="font-size: 1rem;">
        Explore 10 years of METAR data from Delhi NCR to understand the meteorological drivers of winter fog.
    </p>
</div>
""", unsafe_allow_html=True)

df = load_dataset()

if df is None:
    st.error("Dataset not found. Please ensure `02_features.csv` is in the `dataset/` directory.")
    st.stop()


# LIVE DATASET STATS

st.markdown('<div class="section-header">Dataset at a Glance</div>', unsafe_allow_html=True)
total_obs = len(df)
fog_count = int(df["is_fog"].sum())
fog_pct = fog_count / total_obs * 100
avg_vis = df["visibility_m"].mean()

s1, s2, s3, s4 = st.columns(4)
with s1:
    st.markdown(metric_card(f"{total_obs:,}", "Total Observations"), unsafe_allow_html=True)
with s2:
    st.markdown(metric_card(f"{fog_count:,}", "Fog Events"), unsafe_allow_html=True)
with s3:
    st.markdown(metric_card(f"{fog_pct:.1f}%", "Fog Frequency"), unsafe_allow_html=True)
with s4:
    st.markdown(metric_card(f"{avg_vis:,.0f} m", "Mean Visibility"), unsafe_allow_html=True)

section_divider()

# INTERACTIVE FILTERS (Sidebar-style, in an expander)
with st.expander("Filter Data (Interactive)", expanded=False):
    filter_col1, filter_col2, filter_col3 = st.columns(3)
    with filter_col1:
        fog_classes = st.multiselect(
            "Fog Classes",
            options=df["fog_class"].dropna().unique().tolist(),
            default=df["fog_class"].dropna().unique().tolist(),
            key="dash_fog_classes"
        )
    with filter_col2:
        temp_range = st.slider(
            "Temperature Range (C)",
            float(df["temperature"].min()), float(df["temperature"].max()),
            (float(df["temperature"].min()), float(df["temperature"].max())),
            key="dash_temp_range"
        )
    with filter_col3:
        wind_max = st.slider(
            "Max Wind Speed (kt)",
            0.0, float(df["wind_speed"].max()),
            float(df["wind_speed"].max()),
            key="dash_wind_max"
        )

    # Apply filters
    mask = (
        df["fog_class"].isin(fog_classes)
        & df["temperature"].between(temp_range[0], temp_range[1])
        & (df["wind_speed"] <= wind_max)
    )
    df_filtered = df[mask].copy()
    st.caption(f"Showing {len(df_filtered):,} of {total_obs:,} observations after filtering.")

# TABS
tabs = st.tabs([
    "Data Overview",
    "Feature Analysis",
    "Temporal Patterns",
    "Thermodynamics",
    "Wind Analysis"
])

# -- Tab 1: Data Overview --
with tabs[0]:
    st.markdown('<div class="section-header">Fog Class Distribution</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(plot_fog_class_distribution(df_filtered), width="stretch")
    with c2:
        st.plotly_chart(plot_fog_class_log_scale(df_filtered), width="stretch")

    st.markdown('<div class="section-header">Visibility Timeline (Interactive Range Slider)</div>', unsafe_allow_html=True)
    st.plotly_chart(plot_visibility_timeline(df_filtered), width="stretch")

# -- Tab 2: Feature Analysis --
with tabs[1]:
    st.markdown('<div class="section-header">Correlation Analysis</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(plot_correlation_heatmap(df_filtered), width="stretch")
    with c2:
        st.plotly_chart(plot_correlation_with_fog(df_filtered), width="stretch")

    st.markdown('<div class="section-header">Feature Distributions (Fog vs No Fog)</div>', unsafe_allow_html=True)
    available_features = [
        'dewpoint_depression', 'relative_humidity', 'visibility_m',
        'temperature', 'wind_speed', 'vpd', 'qnh', 'cloud_cover'
    ]
    features_to_plot = st.multiselect(
        "Select Features to Compare",
        available_features,
        default=['dewpoint_depression', 'relative_humidity'],
        key="dash_feature_select"
    )
    if features_to_plot:
        # Show in 2-column grid for better layout
        feat_cols = st.columns(2)
        for i, feature in enumerate(features_to_plot):
            with feat_cols[i % 2]:
                st.plotly_chart(plot_feature_distributions(df_filtered, feature), width="stretch")

    st.markdown('<div class="section-header">Box Plots by Fog Severity</div>', unsafe_allow_html=True)
    box_features = st.multiselect(
        "Select Features for Box Plots",
        ['dewpoint_depression', 'relative_humidity', 'temperature', 'wind_speed', 'vpd'],
        default=['dewpoint_depression', 'temperature'],
        key="dash_box_features"
    )
    if box_features:
        st.plotly_chart(plot_boxplots(df_filtered, box_features), width="stretch")

# -- Tab 3: Temporal Patterns --
with tabs[2]:
    st.markdown('<div class="section-header">Fog Probability Heatmap (Hour x Month)</div>', unsafe_allow_html=True)
    st.plotly_chart(plot_hour_month_heatmap(df_filtered), width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-header">Diurnal Cycle</div>', unsafe_allow_html=True)
        st.plotly_chart(plot_diurnal_fog_cycle(df_filtered), width="stretch")

        st.markdown('<div class="section-header">Seasonal Trend</div>', unsafe_allow_html=True)
        st.plotly_chart(plot_seasonal_fog(df_filtered), width="stretch")
    with c2:
        st.markdown('<div class="section-header">Monthly Trend</div>', unsafe_allow_html=True)
        st.plotly_chart(plot_monthly_fog(df_filtered), width="stretch")

        st.markdown('<div class="section-header">Visibility by Hour</div>', unsafe_allow_html=True)
        st.plotly_chart(plot_visibility_by_hour(df_filtered), width="stretch")

# -- Tab 4: Thermodynamics --
with tabs[3]:
    st.markdown('<div class="section-header">Thermodynamics vs Severity</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(plot_dpd_by_severity(df_filtered), width="stretch")
    with c2:
        st.plotly_chart(plot_temp_by_severity(df_filtered), width="stretch")

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(plot_pressure_vs_visibility(df_filtered), width="stretch")
    with c4:
        st.plotly_chart(plot_temp_change_vs_visibility(df_filtered), width="stretch")

# -- Tab 5: Wind Analysis --
with tabs[4]:
    st.markdown('<div class="section-header">Wind Rose During Fog Events</div>', unsafe_allow_html=True)
    st.plotly_chart(plot_wind_rose(df_filtered), width="stretch")

    st.markdown('<div class="section-header">Wind Speed Distribution by Fog Class</div>', unsafe_allow_html=True)
    st.plotly_chart(plot_feature_distributions(df_filtered, "wind_speed"), width="stretch")

footer()
