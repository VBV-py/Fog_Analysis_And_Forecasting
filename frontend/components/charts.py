"""
Interactive Plotly chart builders for the analytics dashboard.
Each function returns a plotly Figure object.
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

# ── Color Palette ──
FOG_COLORS = {
    "No Fog": "#22C55E",
    "Shallow Fog": "#EAB308",
    "Moderate Fog": "#F97316",
    "Dense Fog": "#EF4444",
    "Very Dense Fog": "#A855F7",
}
FOG_CLASS_ORDER = ["No Fog", "Shallow Fog", "Moderate Fog", "Dense Fog", "Very Dense Fog"]
ACCENT = "#6C63FF"
BG_COLOR = "rgba(0,0,0,0)"
PAPER_COLOR = "rgba(0,0,0,0)"
GRID_COLOR = "rgba(255,255,255,0.06)"
TEXT_COLOR = "#CBD5E1"
FONT = "Inter, sans-serif"


def _base_layout(fig, title="", height=500):
    """Apply consistent dark theme layout to a Plotly figure."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color=TEXT_COLOR, family=FONT), x=0.0),
        font=dict(family=FONT, color=TEXT_COLOR, size=12),
        paper_bgcolor=PAPER_COLOR,
        plot_bgcolor=BG_COLOR,
        height=height,
        margin=dict(l=40, r=20, t=50, b=40),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(255,255,255,0.1)",
            font=dict(color=TEXT_COLOR, size=11),
        ),
        xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
        yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
    )
    return fig


# TAB 1: DATA OVERVIEW

def plot_fog_class_distribution(df: pd.DataFrame) -> go.Figure:
    """Bar chart of fog severity class counts."""
    counts = df["fog_class"].value_counts().reindex(FOG_CLASS_ORDER).fillna(0)
    pcts = (counts / len(df) * 100).round(1)

    fig = go.Figure(go.Bar(
        x=counts.index,
        y=counts.values,
        marker_color=[FOG_COLORS.get(c, ACCENT) for c in counts.index],
        text=[f"{v:,.0f}<br>({p}%)" for v, p in zip(counts.values, pcts.values)],
        textposition="outside",
        textfont=dict(size=11, color=TEXT_COLOR),
        hovertemplate="<b>%{x}</b><br>Count: %{y:,.0f}<br>Percentage: %{text}<extra></extra>",
    ))
    return _base_layout(fig, "Fog Severity Class Distribution", height=450)


def plot_fog_class_log_scale(df: pd.DataFrame) -> go.Figure:
    """Log-scale bar chart to reveal rare fog events."""
    counts = df["fog_class"].value_counts().reindex(FOG_CLASS_ORDER).fillna(0)

    fig = go.Figure(go.Bar(
        x=counts.index,
        y=counts.values,
        marker_color=[FOG_COLORS.get(c, ACCENT) for c in counts.index],
        text=[f"{v:,.0f}" for v in counts.values],
        textposition="outside",
        textfont=dict(size=11, color=TEXT_COLOR),
    ))
    fig.update_yaxes(type="log", title="Count (log scale)")
    return _base_layout(fig, "Fog Severity — Log Scale (Reveals Rare Events)", height=450)


def plot_visibility_timeline(df: pd.DataFrame) -> go.Figure:
    """Scatter plot of visibility over the full time range with a range slider."""
    # Downsample for performance
    sample = df.iloc[::10].copy()
    colors = sample["fog_class"].map(FOG_COLORS).fillna(ACCENT)

    fig = go.Figure(go.Scattergl(
        x=sample["datetime"],
        y=sample["visibility_m"],
        mode="markers",
        marker=dict(size=2, color=colors, opacity=0.6),
        hovertemplate="<b>%{x}</b><br>Visibility: %{y:.0f} m<extra></extra>",
    ))
    fig.add_hline(y=1000, line_dash="dash", line_color="#EF4444",
                  annotation_text="Fog threshold (1000 m)")
    fig.update_xaxes(
        rangeslider_visible=True,
        rangeslider_thickness=0.05,
        title="Date",
    )
    fig.update_yaxes(title="Visibility (m)")
    return _base_layout(fig, "Visibility Over Time (2016–2026 DJF)", height=500)


# TAB 2: FEATURE ANALYSIS

def plot_correlation_heatmap(df: pd.DataFrame) -> go.Figure:
    """Heatmap of feature correlations."""
    feature_cols = [
        "temperature", "dewpoint", "wind_speed", "qnh", "visibility_m",
        "cloud_cover", "dewpoint_depression", "relative_humidity", "vpd",
        "wind_u", "wind_v",
    ]
    corr = df[feature_cols].corr()

    fig = go.Figure(go.Heatmap(
        z=corr.values,
        x=corr.columns,
        y=corr.columns,
        colorscale="RdBu_r",
        zmid=0,
        zmin=-1,
        zmax=1,
        text=corr.values.round(2),
        texttemplate="%{text}",
        textfont=dict(size=9),
        hovertemplate="%{x} vs %{y}<br>r = %{z:.3f}<extra></extra>",
    ))
    return _base_layout(fig, "Feature Correlation Heatmap", height=550)


def plot_correlation_with_fog(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart of feature correlations with is_fog."""
    feature_cols = [
        "dewpoint_depression", "relative_humidity", "vpd", "wind_speed",
        "temperature", "dewpoint", "qnh", "cloud_cover", "visibility_m",
        "lowest_cloud_base_ft", "precip_flag",
        "temp_change_3h", "temp_change_6h", "temp_change_12h", "temp_change_24h",
        "pressure_change_3h", "pressure_change_6h",
        "visibility_lag_24h", "wind_speed_min_12h", "cloud_cover_mean_12h",
    ]
    corr = df[feature_cols].corrwith(df["is_fog"]).sort_values()
    colors = [("#EF4444" if v < 0 else "#22C55E") for v in corr.values]

    fig = go.Figure(go.Bar(
        x=corr.values,
        y=corr.index,
        orientation="h",
        marker_color=colors,
        hovertemplate="%{y}<br>r = %{x:.3f}<extra></extra>",
    ))
    fig.update_xaxes(title="Correlation with Fog (is_fog)")
    return _base_layout(fig, "Feature Correlation with Fog Occurrence", height=600)


def plot_feature_distributions(df: pd.DataFrame, feature: str) -> go.Figure:
    """Overlaid histograms for fog vs no-fog."""
    fig = go.Figure()
    for fog_val, color, name in [(0, "#22C55E", "No Fog"), (1, "#EF4444", "Fog")]:
        subset = df[df["is_fog"] == fog_val][feature].dropna()
        fig.add_trace(go.Histogram(
            x=subset,
            name=name,
            marker_color=color,
            opacity=0.6,
            nbinsx=60,
            hovertemplate=f"{name}<br>{feature}: " + "%{x:.2f}<br>Count: %{y}<extra></extra>",
        ))
    fig.update_layout(barmode="overlay")
    fig.update_xaxes(title=feature.replace("_", " ").title())
    fig.update_yaxes(title="Count")
    return _base_layout(fig, f"Distribution: {feature.replace('_', ' ').title()} by Fog Class", height=400)


def plot_boxplots(df: pd.DataFrame, features: list) -> go.Figure:
    """Grid of boxplots for multiple features by fog class."""
    n = len(features)
    fig = make_subplots(rows=1, cols=n, subplot_titles=[f.replace("_", " ").title() for f in features])

    for i, feat in enumerate(features, 1):
        for cls in FOG_CLASS_ORDER:
            subset = df[df["fog_class"] == cls][feat].dropna()
            if len(subset) == 0:
                continue
            fig.add_trace(
                go.Box(
                    y=subset,
                    name=cls,
                    marker_color=FOG_COLORS[cls],
                    showlegend=(i == 1),
                    hovertemplate=f"{cls}<br>{feat}: " + "%{y:.2f}<extra></extra>",
                ),
                row=1, col=i,
            )

    fig.update_layout(height=450, boxmode="group")
    return _base_layout(fig, "Feature Distributions by Fog Severity", height=480)


# TAB 3: TEMPORAL PATTERNS

def plot_diurnal_fog_cycle(df: pd.DataFrame) -> go.Figure:
    """Line chart of fog probability by hour of day."""
    df_t = df.copy()
    df_t["hour"] = pd.to_datetime(df_t["datetime"]).dt.hour
    hourly = df_t.groupby("hour")["is_fog"].mean() * 100

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=hourly.index,
        y=hourly.values,
        mode="lines+markers",
        line=dict(color=ACCENT, width=3),
        marker=dict(size=8, color=ACCENT, line=dict(width=2, color="#0E1117")),
        fill="tozeroy",
        fillcolor="rgba(108, 99, 255, 0.15)",
        hovertemplate="Hour: %{x}:00<br>Fog Probability: %{y:.1f}%<extra></extra>",
    ))
    fig.update_xaxes(title="Hour of Day", dtick=2, range=[-0.5, 23.5])
    fig.update_yaxes(title="Fog Probability (%)")
    return _base_layout(fig, "Diurnal Fog Cycle — Probability by Hour", height=450)


def plot_monthly_fog(df: pd.DataFrame) -> go.Figure:
    """Bar chart of fog events by month."""
    df_t = df.copy()
    df_t["month"] = pd.to_datetime(df_t["datetime"]).dt.month
    month_names = {12: "December", 1: "January", 2: "February"}
    monthly = df_t.groupby("month")["is_fog"].sum()

    fig = go.Figure(go.Bar(
        x=[month_names.get(m, str(m)) for m in monthly.index],
        y=monthly.values,
        marker_color=[ACCENT, "#3B82F6", "#06B6D4"],
        text=[f"{v:,.0f}" for v in monthly.values],
        textposition="outside",
        textfont=dict(color=TEXT_COLOR),
        hovertemplate="%{x}<br>Fog Events: %{y:,.0f}<extra></extra>",
    ))
    fig.update_yaxes(title="Number of Fog Events")
    return _base_layout(fig, "Fog Events by Month (DJF)", height=400)


def plot_seasonal_fog(df: pd.DataFrame) -> go.Figure:
    """Bar chart of fog events by winter season (year)."""
    df_t = df.copy()
    dt = pd.to_datetime(df_t["datetime"])
    df_t["season"] = dt.apply(
        lambda x: f"{x.year-1}–{x.year}" if x.month == 12
        else f"{x.year-1}–{x.year}" if x.month <= 2 else f"{x.year}–{x.year+1}"
    )
    seasonal = df_t.groupby("season")["is_fog"].sum().sort_index()

    fig = go.Figure(go.Bar(
        x=seasonal.index,
        y=seasonal.values,
        marker=dict(
            color=seasonal.values,
            colorscale=[[0, "#06B6D4"], [1, "#6C63FF"]],
            showscale=False,
        ),
        text=[f"{v:,.0f}" for v in seasonal.values],
        textposition="outside",
        textfont=dict(color=TEXT_COLOR),
        hovertemplate="%{x}<br>Fog Events: %{y:,.0f}<extra></extra>",
    ))
    fig.update_yaxes(title="Number of Fog Events")
    return _base_layout(fig, "Fog Events by Winter Season", height=400)


def plot_hour_month_heatmap(df: pd.DataFrame) -> go.Figure:
    """Heatmap of fog frequency by hour × month."""
    df_t = df.copy()
    dt = pd.to_datetime(df_t["datetime"])
    df_t["hour"] = dt.dt.hour
    df_t["month"] = dt.dt.month
    month_names = {12: "Dec", 1: "Jan", 2: "Feb"}
    df_t["month_name"] = df_t["month"].map(month_names)

    pivot = df_t.pivot_table(values="is_fog", index="hour", columns="month_name", aggfunc="mean") * 100
    pivot = pivot[["Dec", "Jan", "Feb"]]

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns,
        y=pivot.index,
        colorscale=[[0, "#0E1117"], [0.5, "#6C63FF"], [1, "#EF4444"]],
        hovertemplate="Month: %{x}<br>Hour: %{y}:00<br>Fog Prob: %{z:.1f}%<extra></extra>",
        colorbar=dict(title="Fog %", tickfont=dict(color=TEXT_COLOR)),
    ))
    fig.update_yaxes(title="Hour of Day", dtick=2)
    fig.update_xaxes(title="Month")
    return _base_layout(fig, "Fog Probability Heatmap — Hour × Month", height=500)


def plot_visibility_by_hour(df: pd.DataFrame) -> go.Figure:
    """Violin plot of visibility by hour."""
    df_t = df.copy()
    df_t["hour"] = pd.to_datetime(df_t["datetime"]).dt.hour
    # Sample for performance
    sample = df_t.sample(min(10000, len(df_t)), random_state=42)

    fig = go.Figure()
    for h in range(0, 24, 3):
        subset = sample[sample["hour"] == h]["visibility_m"]
        fig.add_trace(go.Violin(
            y=subset,
            name=f"{h:02d}:00",
            marker_color=ACCENT,
            line_color=ACCENT,
            opacity=0.7,
            box_visible=True,
            meanline_visible=True,
        ))
    fig.update_yaxes(title="Visibility (m)")
    fig.add_hline(y=1000, line_dash="dash", line_color="#EF4444", annotation_text="Fog threshold")
    return _base_layout(fig, "Visibility Distribution by Hour of Day", height=450)


# TAB 4: METEOROLOGICAL INSIGHTS

def plot_dpd_by_severity(df: pd.DataFrame) -> go.Figure:
    """Violin plot of Dew Point Depression by fog severity."""
    fig = go.Figure()
    for cls in FOG_CLASS_ORDER:
        subset = df[df["fog_class"] == cls]["dewpoint_depression"].dropna()
        if len(subset) == 0:
            continue
        fig.add_trace(go.Violin(
            y=subset,
            name=cls,
            marker_color=FOG_COLORS[cls],
            line_color=FOG_COLORS[cls],
            box_visible=True,
            meanline_visible=True,
        ))
    fig.update_yaxes(title="Dew Point Depression (°C)")
    return _base_layout(fig, "Dew Point Depression by Fog Severity", height=450)


def plot_temp_by_severity(df: pd.DataFrame) -> go.Figure:
    """Violin plot of temperature by fog severity."""
    fig = go.Figure()
    for cls in FOG_CLASS_ORDER:
        subset = df[df["fog_class"] == cls]["temperature"].dropna()
        if len(subset) == 0:
            continue
        fig.add_trace(go.Violin(
            y=subset,
            name=cls,
            marker_color=FOG_COLORS[cls],
            line_color=FOG_COLORS[cls],
            box_visible=True,
            meanline_visible=True,
        ))
    fig.update_yaxes(title="Temperature (°C)")
    return _base_layout(fig, "Temperature by Fog Severity", height=450)


def plot_pressure_vs_visibility(df: pd.DataFrame) -> go.Figure:
    """Scatter plot of pressure vs visibility, colored by fog class."""
    sample = df.dropna(subset=["qnh", "visibility_m"]).sample(min(5000, len(df)), random_state=42)
    colors = sample["fog_class"].map(FOG_COLORS)

    fig = go.Figure()
    for cls in FOG_CLASS_ORDER:
        subset = sample[sample["fog_class"] == cls]
        if len(subset) == 0:
            continue
        fig.add_trace(go.Scattergl(
            x=subset["qnh"],
            y=subset["visibility_m"],
            mode="markers",
            name=cls,
            marker=dict(size=4, color=FOG_COLORS[cls], opacity=0.6),
            hovertemplate=f"{cls}<br>QNH: " + "%{x:.1f} hPa<br>Visibility: %{y:.0f} m<extra></extra>",
        ))
    fig.update_xaxes(title="QNH Pressure (hPa)")
    fig.update_yaxes(title="Visibility (m)")
    fig.add_hline(y=1000, line_dash="dash", line_color="#EF4444", opacity=0.5)
    return _base_layout(fig, "Pressure vs Visibility by Fog Class", height=500)


def plot_temp_change_vs_visibility(df: pd.DataFrame) -> go.Figure:
    """Scatter of 3h temperature change vs visibility."""
    sample = df.dropna(subset=["temp_change_3h", "visibility_m"]).sample(min(5000, len(df)), random_state=42)

    fig = go.Figure()
    for cls in FOG_CLASS_ORDER:
        subset = sample[sample["fog_class"] == cls]
        if len(subset) == 0:
            continue
        fig.add_trace(go.Scattergl(
            x=subset["temp_change_3h"],
            y=subset["visibility_m"],
            mode="markers",
            name=cls,
            marker=dict(size=4, color=FOG_COLORS[cls], opacity=0.6),
            hovertemplate=f"{cls}<br>ΔT(3h): " + "%{x:.1f}°C<br>Visibility: %{y:.0f} m<extra></extra>",
        ))
    fig.update_xaxes(title="3-Hour Temperature Change (°C)")
    fig.update_yaxes(title="Visibility (m)")
    fig.add_hline(y=1000, line_dash="dash", line_color="#EF4444", opacity=0.5)
    return _base_layout(fig, "Temperature Change (3h) vs Visibility", height=500)


def plot_wind_rose(df: pd.DataFrame) -> go.Figure:
    """Polar bar chart of wind direction frequency during fog events."""
    fog_df = df[df["is_fog"] == 1].copy()
    # Bin wind directions into 16 sectors
    bins = np.arange(0, 361, 22.5)
    labels = [
        "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
        "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW",
    ]
    fog_df["dir_bin"] = pd.cut(
        fog_df["wind_direction"] % 360,
        bins=bins,
        labels=labels,
        include_lowest=True,
        right=False,
    )
    dir_counts = fog_df["dir_bin"].value_counts().reindex(labels).fillna(0)
    theta = [i * 22.5 for i in range(16)]

    fig = go.Figure(go.Barpolar(
        r=dir_counts.values,
        theta=theta,
        width=20,
        marker_color=ACCENT,
        opacity=0.8,
        hovertemplate="%{text}<br>Fog Events: %{r:.0f}<extra></extra>",
        text=labels,
    ))
    fig.update_layout(
        polar=dict(
            bgcolor=BG_COLOR,
            radialaxis=dict(gridcolor=GRID_COLOR, tickfont=dict(color=TEXT_COLOR)),
            angularaxis=dict(
                gridcolor=GRID_COLOR,
                tickfont=dict(color=TEXT_COLOR),
                direction="clockwise",
                rotation=90,
            ),
        ),
    )
    return _base_layout(fig, "Wind Rose During Fog Events", height=500)


# TAB 5: MODEL PERFORMANCE

def plot_model_comparison(metadata: dict) -> go.Figure:
    """Grouped bar chart comparing model metrics."""
    models = metadata["models"]
    names = list(models.keys())
    f1_scores = [models[n].get("val_f1", 0) for n in names]
    roc_scores = [models[n].get("val_roc_auc", 0) for n in names]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=names, y=f1_scores, name="F1 Score",
        marker_color=ACCENT,
        text=[f"{v:.4f}" for v in f1_scores],
        textposition="outside",
        textfont=dict(color=TEXT_COLOR),
    ))
    fig.add_trace(go.Bar(
        x=names, y=roc_scores, name="ROC-AUC",
        marker_color="#06B6D4",
        text=[f"{v:.4f}" for v in roc_scores],
        textposition="outside",
        textfont=dict(color=TEXT_COLOR),
    ))
    fig.update_layout(barmode="group", yaxis_range=[0.8, 1.0])
    fig.update_yaxes(title="Score")
    return _base_layout(fig, "Model Performance Comparison", height=450)


def plot_confusion_matrix(
    tp: int, fp: int, fn: int, tn: int, title: str = "Confusion Matrix"
) -> go.Figure:
    """Annotated heatmap confusion matrix."""
    z = [[tn, fp], [fn, tp]]
    labels = [["TN", "FP"], ["FN", "TP"]]
    text = [[f"{labels[i][j]}<br>{z[i][j]}" for j in range(2)] for i in range(2)]

    fig = go.Figure(go.Heatmap(
        z=z,
        x=["Predicted: No Fog", "Predicted: Fog"],
        y=["Actual: No Fog", "Actual: Fog"],
        colorscale=[[0, "#1A1D23"], [1, ACCENT]],
        text=text,
        texttemplate="%{text}",
        textfont=dict(size=14, color="white"),
        hovertemplate="%{y}<br>%{x}<br>Count: %{z}<extra></extra>",
        showscale=False,
    ))
    return _base_layout(fig, title, height=380)
