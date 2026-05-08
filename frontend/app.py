"""
╔══════════════════════════════════════════════════════════════╗
║   CyberGuard AI — Dissertation Demo Application             ║
║   Cloud-Based Cyber Threat Detection Using Blockchain & AI   ║
║                                                              ║
║   Main entry point — run with:                               ║
║     streamlit run app.py                                     ║
╚══════════════════════════════════════════════════════════════╝
"""

import streamlit as st

# ── Page Configuration (must be first Streamlit call) ──
st.set_page_config(
    page_title="CyberGuard AI — Cyber Threat Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Inject Global Styles ──
from utils.styles import inject_global_styles
inject_global_styles()

# ── Import Page Modules ──
from views import home, my_topic, architecture, dataset, detection_demo, results, about

# ── Page Registry ──
PAGE_MAP = {
    "Home": home.render,
    "My Topic": my_topic.render,
    "Architecture": architecture.render,
    "Dataset": dataset.render,
    "Detection Demo": detection_demo.render,
    "Results": results.render,
    "About": about.render,
}
PAGE_KEYS = list(PAGE_MAP.keys())

# ── Top Navbar (website-style) ──
st.markdown("""
<div class="top-navbar">
    <div class="nav-brand">🛡️ CyberGuard AI</div>
</div>
""", unsafe_allow_html=True)

# Navigation using horizontal radio (styled as navbar links via CSS)
selected_page = st.radio(
    "nav",
    PAGE_KEYS,
    index=0,
    horizontal=True,
    label_visibility="collapsed",
)

st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)

# ── Render Selected Page ──
PAGE_MAP[selected_page]()
