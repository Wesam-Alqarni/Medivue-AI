"""
Medivue AI — Main Streamlit Application Entry Point
Run with:  streamlit run app/streamlit_app.py
"""

import os
import sys

# Ensure project root is on the path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import streamlit as st
from app.pwa_inject import inject_pwa

# ─── Page config (must be first Streamlit call) ───────────────────────────────
st.set_page_config(
    page_title="Medivue AI",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Global CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --bg:       #0F172A;
    --panel:    #1E293B;
    --border:   #334155;
    --accent:   #38BDF8;
    --green:    #22C55E;
    --yellow:   #F59E0B;
    --red:      #EF4444;
    --text:     #F1F5F9;
    --muted:    #94A3B8;
}

html, body, [class*="css"] {
    background-color: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Space Grotesk', sans-serif !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--panel) !important;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * { color: var(--text) !important; }

/* Cards */
.mv-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 22px 24px;
    margin-bottom: 18px;
}
.mv-card h3 { color: var(--accent); font-size: 1.05rem; margin-bottom: 10px; }

/* Metric pills */
.mv-pill {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 99px;
    font-size: 0.8rem;
    font-weight: 600;
    letter-spacing: 0.04em;
}
.pill-low    { background: rgba(34,197,94,0.15);  color: #22C55E; border:1px solid rgba(34,197,94,0.3); }
.pill-medium { background: rgba(245,158,11,0.15); color: #F59E0B; border:1px solid rgba(245,158,11,0.3); }
.pill-high   { background: rgba(239,68,68,0.15);  color: #EF4444; border:1px solid rgba(239,68,68,0.3); }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #38BDF8, #6366F1) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 10px 28px !important;
    transition: opacity .2s !important;
}
.stButton > button:hover { opacity: 0.88 !important; }

/* Inputs */
.stTextInput > div > div > input,
.stSelectbox > div > div,
.stNumberInput > div > div > input {
    background: var(--panel) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
}

/* Progress bars */
.stProgress > div > div { background: var(--border) !important; }
.stProgress > div > div > div { background: var(--accent) !important; }

/* Divider */
hr { border-color: var(--border) !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { background: var(--panel) !important; border-radius: 10px; }
.stTabs [data-baseweb="tab"] { color: var(--muted) !important; }
.stTabs [aria-selected="true"] { color: var(--accent) !important; }

/* Disclaimer banner */
.disclaimer {
    background: rgba(245,158,11,0.08);
    border: 1px solid rgba(245,158,11,0.3);
    border-radius: 10px;
    padding: 10px 16px;
    font-size: 0.83rem;
    color: #F59E0B;
    margin-bottom: 16px;
}
</style>
""", unsafe_allow_html=True)

# ─── PWA Support (mobile install) ─────────────────────────────────────────────
inject_pwa()

# ─── Session state defaults ────────────────────────────────────────────────────
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "profile" not in st.session_state:
    st.session_state.profile = {}


# ─── Routing ──────────────────────────────────────────────────────────────────
if not st.session_state.authenticated:
    from app.pages.login import render_login
    render_login()
else:
    # Sidebar navigation
    with st.sidebar:
        st.markdown("""
        <div style='text-align:center; padding: 16px 0 24px 0;'>
            <div style='font-size:2rem;'>🩺</div>
            <div style='font-size:1.25rem; font-weight:700; color:#38BDF8; letter-spacing:0.04em;'>
                Medivue AI
            </div>
            <div style='font-size:0.75rem; color:#94A3B8; margin-top:4px;'>
                Intelligent Health Insights
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        page = st.radio(
            "Navigation",
            ["👤  Profile", "🔬  Symptom Checker", "📖  Disease Explorer"],
            label_visibility="collapsed",
        )
        st.markdown("---")

        if st.session_state.profile:
            p = st.session_state.profile
            st.markdown(f"""
            <div style='font-size:0.82rem; color:#94A3B8;'>
                👤 <b style='color:#F1F5F9;'>{st.session_state.username}</b><br>
                Age: {p.get('age','—')} · {p.get('gender','—')}<br>
                BMI: {p.get('bmi','—')} ({p.get('bmi_cat','—')})
            </div>
            """, unsafe_allow_html=True)
            st.markdown("---")

        if st.button("🚪  Logout"):
            st.session_state.authenticated = False
            st.rerun()

        st.markdown("""
        <div style='font-size:0.72rem; color:#475569; text-align:center; padding-top:12px;'>
            ⚠️ Educational use only.<br>Not a medical diagnostic tool.
        </div>
        """, unsafe_allow_html=True)

    # ── Page rendering ────────────────────────────────────────────────────────
    if "Profile" in page:
        from app.pages.profile import render_profile
        render_profile()
    elif "Symptom" in page:
        from app.pages.symptom_checker import render_symptom_checker
        render_symptom_checker()
    elif "Disease" in page:
        from app.pages.disease_explorer import render_disease_explorer
        render_disease_explorer()
