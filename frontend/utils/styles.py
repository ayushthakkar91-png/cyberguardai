"""
Global CSS styles for the Streamlit application.
Clean, professional light-theme stylesheet with a website-style top navbar.
"""

import streamlit as st


def inject_global_styles():
    """Inject the global CSS stylesheet into the Streamlit page."""
    st.markdown("""
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;700&display=swap');

/* ── Global ── */
.stApp { font-family: 'Inter', sans-serif !important; }

/* ── Hide Streamlit default sidebar, header, hamburger ── */
[data-testid="stSidebarNav"] { display: none !important; }
section[data-testid="stSidebar"] { display: none !important; }
#MainMenu { visibility: hidden; }
header[data-testid="stHeader"] { display: none !important; }
.stDeployButton { display: none !important; }

/* ── Top Navbar Brand ── */
.top-navbar {
    background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
    padding: 14px 32px;
    margin: -1rem -1rem 0 -1rem;
    display: flex;
    align-items: center;
    justify-content: flex-start;
}
.nav-brand {
    font-size: 1.4rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: 0.5px;
}
.nav-divider {
    height: 1px;
    background: #e2e8f0;
    margin: 0 -1rem 1rem -1rem;
}

/* ── Horizontal Radio as Navbar Links ── */
div[data-testid="stHorizontalBlock"]:has(div[role="radiogroup"]) {
    background: #f8fafc;
    border-bottom: 1px solid #e2e8f0;
    margin: 0 -1rem;
    padding: 0 24px;
}
div[role="radiogroup"] {
    gap: 0 !important;
    justify-content: center !important;
}
div[role="radiogroup"] label {
    padding: 12px 22px !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    color: #64748b !important;
    border-bottom: 3px solid transparent !important;
    border-radius: 0 !important;
    background: transparent !important;
    transition: all 0.2s ease !important;
    cursor: pointer !important;
}
div[role="radiogroup"] label:hover {
    color: #2563eb !important;
    background: #eff6ff !important;
}
div[role="radiogroup"] label[data-checked="true"],
div[role="radiogroup"] label:has(input:checked) {
    color: #2563eb !important;
    border-bottom-color: #2563eb !important;
    background: #eff6ff !important;
}
/* Hide the radio circle dot */
div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] {
    pointer-events: none;
}
div[role="radiogroup"] input[type="radio"] {
    display: none !important;
}
/* Hide radio circle indicator */
div[role="radiogroup"] label > div:first-child {
    display: none !important;
}

/* ── Section Card ── */
.section-card {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 24px 28px;
    margin: 12px 0;
}

/* ── Info Card ── */
.info-card {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 20px 24px;
    margin: 8px 0;
    transition: all 0.3s ease;
}
.info-card:hover {
    border-color: #2563eb;
    box-shadow: 0 2px 12px rgba(37, 99, 235, 0.08);
}

/* ── Keyframe Animations ── */
@keyframes glow       { 0%,100%{box-shadow:0 0 8px rgba(37,99,235,.2)}  50%{box-shadow:0 0 20px rgba(37,99,235,.5)} }
@keyframes glowRed    { 0%,100%{box-shadow:0 0 8px rgba(220,38,38,.2)}  50%{box-shadow:0 0 20px rgba(220,38,38,.5)} }
@keyframes fadeInUp   { 0%{opacity:0;transform:translateY(14px)} 100%{opacity:1;transform:translateY(0)} }
@keyframes slideIn    { 0%{opacity:0;transform:translateX(-12px)} 100%{opacity:1;transform:translateX(0)} }

/* ── Pipeline Nodes ── */
.pipeline-container {
    display:flex; align-items:center; justify-content:center;
    gap:0; padding:24px 8px; margin:16px 0;
    background: linear-gradient(135deg, #f0f4ff 0%, #e8ecf8 50%, #f0f4ff 100%);
    border-radius:20px; border:1px solid #cbd5e1;
    overflow-x:auto;
}
.pipe-node {
    display:flex; flex-direction:column; align-items:center; justify-content:center;
    min-width:90px; max-width:110px; padding:14px 8px; border-radius:16px;
    background:#ffffff; border:2px solid #e2e8f0;
    transition:all .4s ease; position:relative;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
.pipe-node .p-icon   { font-size:1.5rem; margin-bottom:4px; }
.pipe-node .p-label  { font-size:.65rem; font-weight:700; color:#64748b; text-align:center; text-transform:uppercase; letter-spacing:.5px; }
.pipe-node .p-sub    { font-size:.55rem; color:#94a3b8; text-align:center; margin-top:2px; }
.pipe-node.active    { border-color:#2563eb; background:#eff6ff; animation:glow 1.5s infinite; }
.pipe-node.active .p-label { color:#2563eb; }
.pipe-node.done      { border-color:#16a34a; background:#f0fdf4; }
.pipe-node.done .p-label   { color:#16a34a; }
.pipe-node.threat    { border-color:#dc2626; background:#fef2f2; animation:glowRed 1s infinite; }
.pipe-node.threat .p-label { color:#dc2626; }

.pipe-arrow          { font-size:.85rem; color:#cbd5e1; margin:0 2px; min-width:18px; text-align:center; }
.pipe-arrow.lit      { color:#2563eb; }
.pipe-arrow.threat-lit { color:#dc2626; }

/* ── Narration Box ── */
.narration {
    border-radius:12px; padding:14px 16px; margin:8px 0;
    animation:fadeInUp .35s ease-out;
}
.narration-title { font-size:.85rem; font-weight:700; }
.narration-body  { font-size:.78rem; color:#334155; margin-top:6px; }
.narration-code  { font-size:.68rem; margin-top:6px; font-family:'JetBrains Mono',monospace; padding:8px; border-radius:8px; }

/* ── Decision Panel ── */
.decision-box {
    background: #f8fafc;
    border-radius:16px; padding:20px; border:1px solid #e2e8f0;
    animation:fadeInUp .5s ease-out;
}
.conf-bar-bg  { background:#e2e8f0; height:12px; border-radius:8px; overflow:hidden; margin:6px 0; }
.conf-bar     { height:100%; border-radius:8px; transition:width 1s ease-out; }

/* ── Feature Importance Rows ── */
.feat-row {
    display:flex; align-items:center; gap:8px;
    padding:8px 12px; margin:4px 0; border-radius:10px;
    background:#f8fafc; border:1px solid #e2e8f0;
    animation:slideIn .4s ease-out;
}
.feat-name   { font-size:.72rem; font-weight:600; color:#7c3aed; min-width:175px; }
.feat-bar-bg { flex:1; height:8px; background:#e2e8f0; border-radius:4px; overflow:hidden; }
.feat-bar    { height:100%; background:linear-gradient(90deg,#7c3aed,#a78bfa); border-radius:4px; }
.feat-reason { font-size:.62rem; color:#64748b; min-width:170px; text-align:right; }

/* ── Event Cards ── */
.event-card {
    background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px;
    padding:10px 14px; margin:5px 0; animation:fadeInUp .3s ease-out;
    display:flex; align-items:center; gap:10px;
}
.ev-time  { font-size:.68rem; color:#94a3b8; min-width:65px; font-family:'JetBrains Mono',monospace; }
.ev-pred  { font-size:.78rem; font-weight:700; }
.ev-pred.safe   { color:#16a34a; }
.ev-pred.danger { color:#dc2626; }
.ev-sev   { font-size:.62rem; padding:2px 8px; border-radius:6px; font-weight:600; }
.sev-low      { background:#f0fdf4; color:#16a34a; }
.sev-medium   { background:#fffbeb; color:#d97706; }
.sev-high     { background:#fef2f2; color:#dc2626; }
.sev-critical { background:#fef2f2; color:#991b1b; border:1px solid #fca5a5; }
.ev-id    { font-size:.58rem; color:#94a3b8; font-family:'JetBrains Mono',monospace; }

/* ── Verify Result ── */
.verify-box   { border-radius:14px; padding:16px; animation:fadeInUp .4s ease-out; }
.verify-ok    { background:#f0fdf4; border:1px solid #16a34a; }
.verify-bad   { background:#fef2f2; border:1px solid #dc2626; }
.verify-warn  { background:#fffbeb; border:1px solid #d97706; }

/* ── Architecture Flow Diagram ── */
.arch-flow {
    display: flex; align-items: center; justify-content: center;
    flex-wrap: wrap; gap: 0; padding: 20px 10px; margin: 16px 0;
    background: linear-gradient(135deg, #f0f4ff, #e8ecf8);
    border-radius: 20px; border: 1px solid #cbd5e1;
}
.arch-node {
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    min-width: 120px; padding: 18px 12px; border-radius: 16px;
    background: #ffffff; border: 2px solid #e2e8f0;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
.arch-node .a-icon  { font-size: 2rem; margin-bottom: 6px; }
.arch-node .a-label { font-size: .75rem; font-weight: 700; color: #1e293b; text-align: center; }
.arch-node .a-desc  { font-size: .6rem; color: #64748b; text-align: center; margin-top: 4px; }
.arch-arrow { font-size: 1.2rem; color: #2563eb; margin: 0 6px; }

/* ── Metric containers ── */
div[data-testid="metric-container"] {
    background: #f8fafc !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 14px !important;
    padding: 16px !important;
}

/* ── Footer ── */
.app-footer {
    text-align: center;
    padding: 16px 0 8px 0;
    color: #64748b;
    font-size: 0.8rem;
}
</style>
""", unsafe_allow_html=True)
