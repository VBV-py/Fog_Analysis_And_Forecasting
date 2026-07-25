"""
Custom CSS styles for the Fog Forecasting Streamlit app.
Injects glassmorphism, gradient text, and premium card effects.
"""

CUSTOM_CSS = """
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Global Overrides ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

/* ── Hide Streamlit branding ── */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* ── Sidebar styling ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0E1117 0%, #1A1D23 100%);
    border-right: 1px solid rgba(108, 99, 255, 0.15);
}

[data-testid="stSidebar"] [data-testid="stMarkdown"] {
    color: #FAFAFA;
}

/* ── Glassmorphism Card ── */
.glass-card {
    background: rgba(255, 255, 255, 0.04);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 16px;
    transition: all 0.3s ease;
}

.glass-card:hover {
    border-color: rgba(108, 99, 255, 0.3);
    box-shadow: 0 8px 32px rgba(108, 99, 255, 0.1);
    transform: translateY(-2px);
}

/* ── Gradient Title ── */
.gradient-title {
    background: linear-gradient(135deg, #6C63FF 0%, #3B82F6 50%, #06B6D4 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-weight: 800;
    font-size: 3.2rem;
    line-height: 1.1;
    margin-bottom: 0.5rem;
}

.gradient-subtitle {
    background: linear-gradient(135deg, #94A3B8 0%, #CBD5E1 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-weight: 400;
    font-size: 1.25rem;
    line-height: 1.6;
}

/* ── Stat Metric Cards ── */
.metric-card {
    background: linear-gradient(135deg, rgba(108, 99, 255, 0.1) 0%, rgba(59, 130, 246, 0.05) 100%);
    border: 1px solid rgba(108, 99, 255, 0.2);
    border-radius: 16px;
    padding: 24px 20px;
    text-align: center;
    transition: all 0.3s ease;
}

.metric-card:hover {
    border-color: rgba(108, 99, 255, 0.5);
    box-shadow: 0 4px 24px rgba(108, 99, 255, 0.15);
    transform: translateY(-4px);
}

.metric-value {
    font-size: 2.5rem;
    font-weight: 800;
    background: linear-gradient(135deg, #6C63FF 0%, #06B6D4 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 4px;
}

.metric-label {
    font-size: 0.85rem;
    color: #94A3B8;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* ── Section Header ── */
.section-header {
    font-size: 1.5rem;
    font-weight: 700;
    color: #E2E8F0;
    margin-bottom: 0.5rem;
    padding-bottom: 8px;
    border-bottom: 2px solid rgba(108, 99, 255, 0.3);
}

/* ── Model Card ── */
.model-card {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    transition: all 0.3s ease;
}

.model-card:hover {
    border-color: rgba(108, 99, 255, 0.4);
    background: rgba(108, 99, 255, 0.05);
}

.model-card .model-name {
    font-size: 1rem;
    font-weight: 700;
    color: #E2E8F0;
    margin-bottom: 8px;
}

.model-card .model-metric {
    font-size: 1.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #6C63FF 0%, #06B6D4 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.model-card .model-metric-label {
    font-size: 0.75rem;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* ── Prediction Result ── */
.result-fog {
    background: linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(239, 68, 68, 0.05) 100%);
    border: 1px solid rgba(239, 68, 68, 0.3);
    border-radius: 16px;
    padding: 32px;
    text-align: center;
}

.result-nofog {
    background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(34, 197, 94, 0.05) 100%);
    border: 1px solid rgba(34, 197, 94, 0.3);
    border-radius: 16px;
    padding: 32px;
    text-align: center;
}

/* ── Chart Container ── */
.chart-container {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 16px;
}

.chart-title {
    font-size: 1rem;
    font-weight: 600;
    color: #CBD5E1;
    margin-bottom: 8px;
}

.chart-caption {
    font-size: 0.8rem;
    color: #64748B;
    font-style: italic;
    margin-top: 8px;
}

/* ── Tabs styling ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(255, 255, 255, 0.02);
    border-radius: 12px;
    padding: 4px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 8px 20px;
    font-weight: 500;
    color: #94A3B8;
}

.stTabs [aria-selected="true"] {
    background: rgba(108, 99, 255, 0.15) !important;
    color: #FAFAFA !important;
    border-bottom-color: #6C63FF !important;
}

/* ── Button styling ── */
.stButton > button {
    background: linear-gradient(135deg, #6C63FF 0%, #3B82F6 100%);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 12px 32px;
    font-weight: 600;
    font-size: 1rem;
    transition: all 0.3s ease;
    box-shadow: 0 4px 16px rgba(108, 99, 255, 0.3);
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 24px rgba(108, 99, 255, 0.5);
}

/* ── Divider ── */
.custom-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(108, 99, 255, 0.3), transparent);
    margin: 32px 0;
}

/* ── Badge ── */
.badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.5px;
}

.badge-fog { background: rgba(239, 68, 68, 0.2); color: #FCA5A5; }
.badge-nofog { background: rgba(34, 197, 94, 0.2); color: #86EFAC; }
.badge-moderate { background: rgba(245, 158, 11, 0.2); color: #FCD34D; }
.badge-dense { background: rgba(239, 68, 68, 0.2); color: #FCA5A5; }
.badge-shallow { background: rgba(234, 179, 8, 0.2); color: #FDE047; }

/* ── Expander ── */
.streamlit-expanderHeader {
    background: rgba(255, 255, 255, 0.03) !important;
    border-radius: 8px !important;
}

/* ── Auth form styling ── */
.auth-container {
    max-width: 420px;
    margin: 0 auto;
    padding: 40px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    backdrop-filter: blur(12px);
}

/* ── Footer ── */
.custom-footer {
    text-align: center;
    padding: 24px;
    color: #475569;
    font-size: 0.8rem;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    margin-top: 48px;
}
</style>
"""


def inject_css():
    """Inject custom CSS into the Streamlit app."""
    import streamlit as st
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def metric_card(value: str, label: str) -> str:
    """Return HTML for a metric card."""
    return f"""
    <div class="metric-card">
        <div class="metric-value">{value}</div>
        <div class="metric-label">{label}</div>
    </div>
    """


def glass_card(content: str) -> str:
    """Return HTML wrapped in a glass card."""
    return f"""
    <div class="glass-card">
        {content}
    </div>
    """


def model_card(name: str, f1: str, roc_auc: str, icon: str = "") -> str:
    """Return HTML for a model comparison card."""
    return f"""
    <div class="model-card">
        <div style="font-size: 1.5rem; margin-bottom: 8px;">{icon}</div>
        <div class="model-name">{name}</div>
        <div class="model-metric">{f1}</div>
        <div class="model-metric-label">F1 Score</div>
        <div style="margin-top: 8px; color: #64748B; font-size: 0.85rem;">
            ROC-AUC: <span style="color: #94A3B8; font-weight: 600;">{roc_auc}</span>
        </div>
    </div>
    """


def section_divider():
    """Insert a styled divider."""
    import streamlit as st
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)


def footer():
    """Render a custom footer."""
    import streamlit as st
    st.markdown("""
    <div class="custom-footer">
        Day-Ahead Fog Forecasting System · Built with Streamlit · 
        Data: IMD METAR 2016–2026 · Delhi NCR (VIDP)<br>
        <span style="color: #334155;">2026 · For research and educational purposes</span>
    </div>
    """, unsafe_allow_html=True)
