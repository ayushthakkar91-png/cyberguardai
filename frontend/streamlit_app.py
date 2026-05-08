"""
╔══════════════════════════════════════════════════════════════╗
║   CyberGuard AI — Educational Threat Detection Dashboard    ║
║   Streamlit single-file application                          ║
║                                                              ║
║   Demonstrates how an AI-based intrusion detection system    ║
║   works: Traffic → Features → API → ML → DB → Blockchain    ║
╚══════════════════════════════════════════════════════════════╝

Run:
    pip install streamlit requests pandas plotly
    streamlit run streamlit_app.py

Backend: Expects FastAPI at API_BASE_URL (default http://localhost:8000)
"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import json
import os
import random
import hashlib
from datetime import datetime

# ═══════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════

API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000")

st.set_page_config(
    page_title="CyberGuard AI — Threat Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════
# SESSION STATE DEFAULTS
# ═══════════════════════════════════════════════════════════════

DEFAULTS = {
    "sim_result": None,         # Latest simulation result
    "sim_type": None,           # Which profile was simulated
    "animating": False,         # Whether animation is in progress
    "demo_log": [],             # History of simulation results
    "api_online": None,         # Cached API status
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ═══════════════════════════════════════════════════════════════
# LOCAL ATTACK VECTORS (from CICIDS2017 dataset)
# ═══════════════════════════════════════════════════════════════

VECTORS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attack_vectors.json")

@st.cache_data
def load_vectors():
    """Load pre-extracted feature vectors from the CICIDS2017 dataset."""
    if os.path.exists(VECTORS_FILE):
        with open(VECTORS_FILE) as f:
            return json.load(f)
    return None

ATTACK_DATA = load_vectors()
FEATURE_NAMES = ATTACK_DATA.get("features_order", []) if ATTACK_DATA else []

# ═══════════════════════════════════════════════════════════════
# BEHAVIOUR PROFILES
# Mapping safe descriptions to the underlying feature categories.
# These are NOT attack tools — they are educational traffic patterns.
# ═══════════════════════════════════════════════════════════════

PROFILES = {
    "Normal": {
        "icon": "🟢",
        "label": "Normal User Activity",
        "desc": "Regular web browsing and file downloads — the baseline of safe traffic.",
        "vector_key": "Normal",
        "feature_hints": "Flow Duration: ~2.5M μs | Packets: 10 | Bytes/s: 31K — typical browsing",
        "ai_check": "Checking packet rate, flow duration, payload size... all within normal range.",
        "reason": "Normal byte rate, standard packet sizes, sustained connection — regular web browsing.",
        "actor": "👤 Regular User",
        "action": "browsing website normally",
    },
    "DDoS": {
        "icon": "🔴",
        "label": "High Traffic Burst Pattern",
        "desc": "Simulates a sudden spike of network traffic overwhelming a server.",
        "vector_key": "DDoS",
        "feature_hints": "Bwd Pkt Len Max: 7,215 | Flow Bytes/s: 68K | Total Bwd: 11,607 — abnormally huge!",
        "ai_check": "⚠ Extremely high backward packet length! Massive byte rate! Checking amplification patterns...",
        "reason": "Abnormally large backward packets + extreme byte rate = volumetric flood attack.",
        "actor": "💻 Traffic Generator",
        "action": "flooding server with 10,000+ packets/sec",
    },
    "Brute Force": {
        "icon": "🟠",
        "label": "Repeated Authentication Attempts",
        "desc": "Simulates many rapid login attempts with different credentials.",
        "vector_key": "Brute Force",
        "feature_hints": "Fwd PSH Flags: 1 | Flow Duration: 228 μs | Fwd Pkt Len: 14 — rapid tiny payloads",
        "ai_check": "⚠ Push flags set! Very short connections! Small consistent payloads — automated tool detected!",
        "reason": "PSH flags + tiny payloads + rapid reconnections = automated credential stuffing.",
        "actor": "💻 Auto-Login Script",
        "action": "trying credentials: admin123, password1, qwerty...",
    },
    "Port Scan": {
        "icon": "🟡",
        "label": "Port Probing Behaviour",
        "desc": "Simulates sequential connection attempts to discover open ports.",
        "vector_key": "Port Scan",
        "feature_hints": "Flow Duration: 44 μs | Total Fwd Pkts: 1 | Pkt Len Mean: 2.0 — micro-probes, no payload",
        "ai_check": "⚠ Extremely short flow! Single packet! No payload! Classic SYN scan pattern detected!",
        "reason": "Microsecond flows + single SYN per port + no data = automated port scanner.",
        "actor": "💻 Port Scanner",
        "action": "probing ports 22, 80, 443, 3306, 8080...",
    },
}

# Feature importance per classification (pre-computed from model)
FEATURE_IMPORTANCE = {
    "DDoS": [
        ("Bwd Packet Length Max", 0.18, "Very large backward packets — server replies overwhelmed"),
        ("Total Length of Bwd Packets", 0.15, "Massive total response data — amplification attack"),
        ("Bwd Packet Length Mean", 0.12, "Avg response size abnormally high"),
        ("Flow Bytes/s", 0.10, "Extreme byte rate per second"),
        ("Avg Bwd Segment Size", 0.08, "Large backward segments indicate flooding"),
    ],
    "Port Scan": [
        ("Flow Duration", 0.22, "Extremely short flows — quick probe and disconnect"),
        ("Flow Packets/s", 0.18, "Very high packet rate with minimal data"),
        ("Total Fwd Packets", 0.12, "Single forward packet per flow (SYN probe)"),
        ("Init_Win_bytes_forward", 0.10, "Standard scanner window size detected"),
        ("Fwd Header Length", 0.09, "Only TCP headers, no payload — pure recon"),
    ],
    "Brute Force": [
        ("Fwd PSH Flags", 0.20, "Push flags set — sending login data repeatedly"),
        ("Flow Duration", 0.15, "Very short connections — rapid login attempts"),
        ("Total Fwd Packets", 0.12, "Small packet count per attempt"),
        ("Fwd Packet Length Mean", 0.10, "Small consistent payloads — automated tool"),
        ("SYN Flag Count", 0.08, "New connections for each password attempt"),
    ],
    "Normal": [
        ("Flow Duration", 0.15, "Normal duration — sustained browsing session"),
        ("Total Fwd Packets", 0.12, "Standard packet count for web request"),
        ("Flow Bytes/s", 0.10, "Normal byte rate — no flooding"),
        ("Packet Length Mean", 0.08, "Typical packet sizes for HTTP traffic"),
        ("Init_Win_bytes_forward", 0.07, "Standard TCP window — legitimate OS"),
    ],
}

# ═══════════════════════════════════════════════════════════════
# CSS — Dark Cybersecurity Theme
# ═══════════════════════════════════════════════════════════════

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;700&display=swap');

.stApp { font-family: 'Inter', sans-serif !important; }

/* ── Keyframe Animations ── */
@keyframes glow       { 0%,100%{box-shadow:0 0 8px rgba(6,182,212,.3)}  50%{box-shadow:0 0 24px rgba(6,182,212,.7)} }
@keyframes glowRed    { 0%,100%{box-shadow:0 0 8px rgba(239,68,68,.3)}  50%{box-shadow:0 0 24px rgba(239,68,68,.7)} }
@keyframes fadeInUp   { 0%{opacity:0;transform:translateY(14px)} 100%{opacity:1;transform:translateY(0)} }
@keyframes slideIn    { 0%{opacity:0;transform:translateX(-12px)} 100%{opacity:1;transform:translateX(0)} }
@keyframes pulse      { 0%,100%{opacity:.7} 50%{opacity:1} }

/* ── Pipeline Nodes ── */
.pipeline-container {
    display:flex; align-items:center; justify-content:center;
    gap:0; padding:24px 8px; margin:16px 0;
    background:linear-gradient(135deg,#0f172a 0%,#1e1b4b 50%,#0f172a 100%);
    border-radius:20px; border:1px solid #334155;
    overflow-x:auto;
}
.pipe-node {
    display:flex; flex-direction:column; align-items:center; justify-content:center;
    min-width:84px; max-width:100px; padding:14px 6px; border-radius:16px;
    background:rgba(30,41,59,.8); border:2px solid #334155;
    transition:all .4s ease; position:relative;
}
.pipe-node .p-icon   { font-size:1.5rem; margin-bottom:4px; }
.pipe-node .p-label  { font-size:.62rem; font-weight:700; color:#94a3b8; text-align:center; text-transform:uppercase; letter-spacing:.5px; }
.pipe-node .p-sub    { font-size:.52rem; color:#64748b; text-align:center; margin-top:2px; }
.pipe-node.active    { border-color:#06b6d4; background:rgba(6,182,212,.1);  animation:glow 1.5s infinite; }
.pipe-node.active .p-label { color:#06b6d4; }
.pipe-node.done      { border-color:#22c55e; background:rgba(34,197,94,.08); }
.pipe-node.done .p-label   { color:#22c55e; }
.pipe-node.threat    { border-color:#ef4444; background:rgba(239,68,68,.08); animation:glowRed 1s infinite; }
.pipe-node.threat .p-label { color:#ef4444; }

.pipe-arrow          { font-size:.85rem; color:#334155; margin:0 2px; min-width:18px; text-align:center; }
.pipe-arrow.lit      { color:#06b6d4; }
.pipe-arrow.threat-lit { color:#ef4444; }

/* ── Narration Box ── */
.narration {
    border-radius:12px; padding:14px 16px; margin:8px 0;
    animation:fadeInUp .35s ease-out;
}
.narration-title { font-size:.85rem; font-weight:700; }
.narration-body  { font-size:.78rem; color:#e2e8f0; margin-top:6px; }
.narration-code  { font-size:.68rem; margin-top:6px; font-family:'JetBrains Mono',monospace; padding:8px; border-radius:8px; }

/* ── Decision Panel ── */
.decision-box {
    background:linear-gradient(135deg,#0f172a,#1a1a2e);
    border-radius:16px; padding:20px; border:1px solid #334155;
    animation:fadeInUp .5s ease-out;
}
.conf-bar-bg  { background:#1e293b; height:12px; border-radius:8px; overflow:hidden; margin:6px 0; }
.conf-bar     { height:100%; border-radius:8px; transition:width 1s ease-out; }

/* ── Feature Importance Rows ── */
.feat-row {
    display:flex; align-items:center; gap:8px;
    padding:8px 12px; margin:4px 0; border-radius:10px;
    background:rgba(30,41,59,.5); border:1px solid #1e293b;
    animation:slideIn .4s ease-out;
}
.feat-name   { font-size:.72rem; font-weight:600; color:#8b5cf6; min-width:175px; }
.feat-bar-bg { flex:1; height:8px; background:#1e293b; border-radius:4px; overflow:hidden; }
.feat-bar    { height:100%; background:linear-gradient(90deg,#8b5cf6,#a78bfa); border-radius:4px; }
.feat-reason { font-size:.62rem; color:#94a3b8; min-width:170px; text-align:right; }

/* ── Event Cards ── */
.event-card {
    background:rgba(30,41,59,.6); border:1px solid #334155; border-radius:12px;
    padding:10px 14px; margin:5px 0; animation:fadeInUp .3s ease-out;
    display:flex; align-items:center; gap:10px;
}
.ev-time  { font-size:.68rem; color:#64748b; min-width:65px; font-family:'JetBrains Mono',monospace; }
.ev-pred  { font-size:.78rem; font-weight:700; }
.ev-pred.safe   { color:#22c55e; }
.ev-pred.danger { color:#ef4444; }
.ev-sev   { font-size:.62rem; padding:2px 8px; border-radius:6px; font-weight:600; }
.sev-low      { background:rgba(34,197,94,.15); color:#22c55e; }
.sev-medium   { background:rgba(245,158,11,.15); color:#f59e0b; }
.sev-high     { background:rgba(239,68,68,.15); color:#ef4444; }
.sev-critical { background:rgba(239,68,68,.3);  color:#fca5a5; }
.ev-id    { font-size:.58rem; color:#475569; font-family:'JetBrains Mono',monospace; }

/* ── Verify Result ── */
.verify-box   { border-radius:14px; padding:16px; animation:fadeInUp .4s ease-out; }
.verify-ok    { background:rgba(34,197,94,.1);  border:1px solid #22c55e; }
.verify-bad   { background:rgba(239,68,68,.1);  border:1px solid #ef4444; }
.verify-warn  { background:rgba(245,158,11,.1); border:1px solid #f59e0b; }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# API HELPERS  (with mock-data fallback)
# ═══════════════════════════════════════════════════════════════

def api_get(path: str):
    """GET request to backend. Returns parsed JSON or None."""
    try:
        r = requests.get(f"{API_BASE_URL}/{path}", timeout=4)
        return r.json() if r.ok else None
    except Exception:
        return None

def api_post(path: str, payload: dict):
    """POST request to backend. Returns parsed JSON or None."""
    try:
        r = requests.post(f"{API_BASE_URL}/{path}", json=payload, timeout=6)
        return r.json() if r.ok else None
    except Exception:
        return None

def generate_feature_vector(profile_key: str) -> list:
    """
    Generate a realistic feature vector for the given behaviour profile.
    Uses real templates from CICIDS2017 if available, otherwise falls back
    to synthetic generation based on known statistical distributions.
    """
    if ATTACK_DATA:
        templates = ATTACK_DATA.get(profile_key, ATTACK_DATA.get("Normal", []))
        if templates:
            base = random.choice(templates)
            # Add tiny noise (1%) to make each run unique
            return [v * random.uniform(0.99, 1.01) if v != 0 else 0 for v in base]

    # Fallback: generate a synthetic 77-feature vector
    if profile_key == "Normal":
        return [random.uniform(0, 1e6)] + [random.uniform(0, 20) for _ in range(76)]
    elif profile_key == "DDoS":
        return [random.uniform(1e5, 1e7)] + [random.uniform(50, 500) for _ in range(76)]
    elif profile_key == "Brute Force":
        return [random.uniform(100, 1000)] + [random.uniform(1, 30) for _ in range(76)]
    else:  # Port Scan
        return [random.uniform(20, 100)] + [random.uniform(0, 10) for _ in range(76)]

def mock_predict(profile_key: str) -> dict:
    """Generate a mock prediction response when the API is unavailable."""
    labels = {"Normal": "Normal", "DDoS": "DDoS", "Brute Force": "Brute Force", "Port Scan": "Port Scan"}
    sevs   = {"Normal": "Low", "DDoS": "Critical", "Brute Force": "High", "Port Scan": "Medium"}
    return {
        "event_id": f"mock-{hashlib.md5(str(time.time()).encode()).hexdigest()[:12]}",
        "prediction": labels.get(profile_key, "Normal"),
        "confidence": round(random.uniform(0.85, 0.99), 4),
        "severity": sevs.get(profile_key, "Low"),
        "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=40))}",
    }

def mock_events() -> list:
    """Generate mock events when the API is unavailable."""
    types = ["Normal", "DDoS", "Port Scan", "Brute Force"]
    sevs  = {"Normal": "Low", "DDoS": "Critical", "Port Scan": "Medium", "Brute Force": "High"}
    evts  = []
    for i in range(15):
        t = random.choice(types)
        evts.append({
            "event_id": f"mock-{hashlib.md5(str(i+time.time()).encode()).hexdigest()[:12]}",
            "timestamp": datetime.utcnow().isoformat(),
            "prediction": t,
            "confidence": round(random.uniform(0.7, 0.99), 4),
            "severity": sevs[t],
        })
    return evts

def mock_stats() -> dict:
    """Generate mock stats when the API is unavailable."""
    return {
        "total_events": random.randint(50, 200),
        "by_type": {"Normal": random.randint(30, 100), "DDoS": random.randint(5, 30),
                    "Port Scan": random.randint(3, 20), "Brute Force": random.randint(2, 15)},
    }

# ═══════════════════════════════════════════════════════════════
# PIPELINE HTML BUILDER
# ═══════════════════════════════════════════════════════════════

def build_pipeline_html(stage: int = 0, pred: str = "?", is_threat: bool = False) -> str:
    """
    Build the 8-stage pipeline HTML. Stages 0-8 control lighting:
      0 = all dim (idle)
      1 = Traffic lit
      ...
      8 = Verification lit (all done)
    """
    nodes = [
        ("📡", "Traffic",     "Network packet"),
        ("🔢", "Features",    "77 dimensions"),
        ("🌐", "FastAPI",     "POST /predict"),
        ("🧠", "ML Model",    "Random Forest"),
        ("🏷", "Prediction",  pred if stage >= 5 else "—"),
        ("💾", "MongoDB",     "Event stored"),
        ("🔗", "Blockchain",  "SHA-256 hash"),
        ("✅", "Verified",    "Integrity ✓"),
    ]
    html = '<div class="pipeline-container">'
    for i, (icon, label, sub) in enumerate(nodes):
        if i > 0:
            a_cls = ""
            if i <= stage:
                a_cls = "threat-lit" if (is_threat and i >= 4) else "lit"
            html += f'<div class="pipe-arrow {a_cls}">▸▸</div>'
        cls = ""
        if i < stage:
            cls = "threat" if (is_threat and i >= 4) else "done"
        elif i == stage:
            cls = "active"
        html += f'''<div class="pipe-node {cls}">
            <div class="p-icon">{icon}</div>
            <div class="p-label">{label}</div>
            <div class="p-sub">{sub}</div>
        </div>'''
    html += '</div>'
    return html

def narration_html(title: str, body: str, code: str = "", color: str = "#06b6d4", border: str = "#334155") -> str:
    """Render a styled narration box below the pipeline."""
    code_block = f'<div class="narration-code" style="background:rgba({_hex_to_rgb(color)},.08);color:{color}">{code}</div>' if code else ""
    return f"""
<div class="narration" style="background:rgba(30,41,59,.8);border:1px solid {border}">
    <div class="narration-title" style="color:{color}">{title}</div>
    <div class="narration-body">{body}</div>
    {code_block}
</div>"""

def _hex_to_rgb(hex_color: str) -> str:
    """Convert '#rrggbb' to 'r,g,b' for CSS rgba()."""
    h = hex_color.lstrip("#")
    return ",".join(str(int(h[i:i+2], 16)) for i in (0, 2, 4))

# ═══════════════════════════════════════════════════════════════
# SIDEBAR — Controls & Profile Selection
# ═══════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("## 🛡️ CyberGuard AI")
    st.caption("Educational Threat Detection Dashboard")
    st.divider()

    # API Health Check
    health = api_get("")
    api_online = health is not None
    st.session_state.api_online = api_online
    if api_online:
        st.markdown("🟢 **Backend Online**")
    else:
        st.markdown("🔴 **Backend Offline** — using mock data")
    st.divider()

    # Profile Selection
    st.markdown("### 🎯 Behaviour Profile")
    selected_profile = st.selectbox(
        "Select traffic pattern:",
        list(PROFILES.keys()),
        format_func=lambda k: f"{PROFILES[k]['icon']} {PROFILES[k]['label']}",
    )
    st.caption(PROFILES[selected_profile]["desc"])
    st.divider()

    # Quick Reference
    st.markdown("### 📖 How to Use")
    st.markdown("""
1. **Pick a profile** above
2. Click **▶ Run Simulation**
3. Watch the pipeline animate
4. Read the AI's decision
5. Explore the monitoring charts
6. Try the **Tamper Demo** to see blockchain verification
    """)
    st.divider()
    st.caption("v3.0 · Random Forest · CICIDS2017 · Ethereum")

# ═══════════════════════════════════════════════════════════════
# MAIN — HEADER
# ═══════════════════════════════════════════════════════════════

st.markdown("# 🛡️ CyberGuard AI — Threat Intelligence Dashboard")
st.caption("An educational visualisation of how AI-based intrusion detection systems work internally.")

# ── KPI Bar ──
stats = api_get("stats") if api_online else mock_stats()
if stats:
    total = stats.get("total_events", 0)
    by_type = stats.get("by_type", {})
    normal_count = by_type.get("Normal", 0)
    threat_count = total - normal_count
    threat_rate = (threat_count / total * 100) if total else 0
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Scanned", f"{total:,}")
    k2.metric("Threats Found", f"{threat_count:,}")
    k3.metric("Clean Traffic", f"{normal_count:,}")
    k4.metric("Threat Rate", f"{threat_rate:.1f}%")

st.divider()

# ═══════════════════════════════════════════════════════════════
# SECTION 1  — ANIMATED SYSTEM FLOW PIPELINE
# ═══════════════════════════════════════════════════════════════

st.markdown("## 📡 System Flow")
st.caption("Each stage lights up in sequence as data passes through the detection pipeline.")

pipeline_ph = st.empty()   # HTML placeholder for pipeline
narration_ph = st.empty()  # Narration box below pipeline

# Show resting state
sim = st.session_state.sim_result
if sim and not st.session_state.animating:
    _p = sim.get("prediction", "?")
    pipeline_ph.markdown(build_pipeline_html(8, _p, _p != "Normal"), unsafe_allow_html=True)
else:
    pipeline_ph.markdown(build_pipeline_html(0), unsafe_allow_html=True)

st.divider()

# ═══════════════════════════════════════════════════════════════
# SECTION 2 + 3  — SIMULATION CONTROLS  +  AI DECISION
# ═══════════════════════════════════════════════════════════════

sim_col, dec_col = st.columns([2, 3])

with sim_col:
    st.markdown("## 🎮 Simulation")
    st.caption("Generate synthetic traffic matching the selected behaviour profile.")

    p = PROFILES[selected_profile]

    # Big launch button
    launch = st.button(
        f"▶  Run Simulation — {p['label']}",
        type="primary",
        width="stretch",
    )

    if launch:
        st.session_state.animating = True
        ctx = p
        is_attack = selected_profile != "Normal"

        # ── Stage 1: Traffic Source ──
        pipeline_ph.markdown(build_pipeline_html(1), unsafe_allow_html=True)
        narration_ph.markdown(narration_html(
            f"📡 Stage 1 — Traffic Source",
            f"<strong>{ctx['actor']}</strong> is {ctx['action']}",
            f"{'🔴 Suspicious pattern incoming...' if is_attack else '🟢 Legitimate traffic detected'}",
            "#06b6d4",
        ), unsafe_allow_html=True)
        time.sleep(0.7)

        # ── Stage 2: Feature Extraction ──
        pipeline_ph.markdown(build_pipeline_html(2), unsafe_allow_html=True)
        narration_ph.markdown(narration_html(
            "🔢 Stage 2 — Feature Extraction",
            "Extracting 77 numerical features from the raw network packet...",
            ctx["feature_hints"],
            "#8b5cf6",
        ), unsafe_allow_html=True)
        time.sleep(0.9)

        # ── Stage 3: API Gateway ──
        pipeline_ph.markdown(build_pipeline_html(3), unsafe_allow_html=True)
        narration_ph.markdown(narration_html(
            "🌐 Stage 3 — FastAPI Gateway",
            "Feature vector sent to <code>POST /predict</code> endpoint.",
            f"Request → {API_BASE_URL}/predict  (77 features)",
            "#3b82f6",
        ), unsafe_allow_html=True)
        time.sleep(0.6)

        # ── Stage 4: ML Model (actual API call) ──
        pipeline_ph.markdown(build_pipeline_html(4, "Analysing..."), unsafe_allow_html=True)
        border_c = "#ef4444" if is_attack else "#334155"
        narration_ph.markdown(narration_html(
            "🧠 Stage 4 — Random Forest Classifier",
            "100 decision trees are voting on this packet...",
            ctx["ai_check"],
            "#a78bfa" if not is_attack else "#fca5a5",
            border_c,
        ), unsafe_allow_html=True)

        # Generate vector and call API (or mock)
        features = generate_feature_vector(selected_profile)
        if api_online:
            result = api_post("predict", {"features": features})
        else:
            result = None
        if not result:
            result = mock_predict(selected_profile)
        time.sleep(0.7)

        pred = result.get("prediction", "?")
        conf = result.get("confidence", 0)
        is_threat = pred != "Normal"
        threat_color = "#ef4444" if is_threat else "#22c55e"

        # ── Stage 5: Classification ──
        pipeline_ph.markdown(build_pipeline_html(5, pred, is_threat), unsafe_allow_html=True)
        narration_ph.markdown(narration_html(
            f"{'🚨' if is_threat else '✅'} Stage 5 — Classification: {pred} ({conf*100:.0f}%)",
            ctx["reason"],
            color=threat_color,
            border=threat_color,
        ), unsafe_allow_html=True)
        time.sleep(0.7)

        # ── Stage 6: Database ──
        eid = result.get("event_id", "?")
        pipeline_ph.markdown(build_pipeline_html(6, pred, is_threat), unsafe_allow_html=True)
        narration_ph.markdown(narration_html(
            "💾 Stage 6 — MongoDB Log",
            "Event record stored in the database for audit trail.",
            f"Event ID: {eid[:28]}…",
            "#06b6d4",
        ), unsafe_allow_html=True)
        time.sleep(0.5)

        # ── Stage 7: Blockchain ──
        tx = str(result.get("tx_hash", "") or "")[:28]
        pipeline_ph.markdown(build_pipeline_html(7, pred, is_threat), unsafe_allow_html=True)
        narration_ph.markdown(narration_html(
            "🔗 Stage 7 — Blockchain Hash",
            "SHA-256 hash of event data recorded on Ethereum — tamper-proof evidence.",
            f"TX: {tx}…" if tx else "Blockchain logging disabled",
            "#fbbf24", "#fcd34d",
        ), unsafe_allow_html=True)
        time.sleep(0.5)

        # ── Stage 8: Verified ──
        pipeline_ph.markdown(build_pipeline_html(8, pred, is_threat), unsafe_allow_html=True)
        if is_threat:
            narration_ph.markdown(f"""
<div class="narration" style="background:rgba(239,68,68,.1);border:2px solid #ef4444">
    <div style="font-size:1rem;font-weight:800;color:#ef4444">🚨 THREAT DETECTED & LOGGED</div>
    <div style="font-size:.82rem;color:#fca5a5;margin-top:6px">
        <strong>{ctx['actor']}</strong> — pattern classified as <strong>{pred}</strong> with {conf*100:.0f}% confidence.<br>
        Evidence permanently recorded for forensic analysis.
    </div>
</div>""", unsafe_allow_html=True)
        else:
            narration_ph.markdown(f"""
<div class="narration" style="background:rgba(34,197,94,.1);border:2px solid #22c55e">
    <div style="font-size:1rem;font-weight:800;color:#22c55e">✅ TRAFFIC CLEARED</div>
    <div style="font-size:.82rem;color:#86efac;margin-top:6px">
        <strong>{ctx['actor']}</strong> — normal activity confirmed with {conf*100:.0f}% confidence.
    </div>
</div>""", unsafe_allow_html=True)

        # Save result
        st.session_state.sim_result = result
        st.session_state.sim_type = selected_profile
        st.session_state.demo_log.insert(0, result)
        if len(st.session_state.demo_log) > 50:
            st.session_state.demo_log = st.session_state.demo_log[:50]
        st.session_state.animating = False

    # Debug info
    with st.expander("🔧 Debug: Feature Vector"):
        if st.session_state.sim_result:
            st.caption(f"Profile: {st.session_state.sim_type} | Features: 77 dimensions")
            st.json(st.session_state.sim_result)
        else:
            st.caption("No simulation run yet.")

# ═══════════════════════════════════════════════════════════════
# SECTION 3  — AI DECISION EXPLANATION (right column)
# ═══════════════════════════════════════════════════════════════

with dec_col:
    st.markdown("## 🧠 AI Decision Explanation")

    if st.session_state.sim_result:
        r = st.session_state.sim_result
        pred = r.get("prediction", "?")
        conf = r.get("confidence", 0)
        sev = r.get("severity", "Low")
        eid = r.get("event_id", "?")
        tx = str(r.get("tx_hash", "") or "")[:28]
        is_threat = pred != "Normal"

        color_map = {"Normal": "#22c55e", "DDoS": "#ef4444", "Port Scan": "#f59e0b", "Brute Force": "#f97316"}
        sev_cls = {"Low": "sev-low", "Medium": "sev-medium", "High": "sev-high", "Critical": "sev-critical"}
        bar_color = "#22c55e" if not is_threat else ("#ef4444" if conf > 0.7 else "#f59e0b")
        pc = color_map.get(pred, "#94a3b8")

        # Result card
        st.markdown(f"""
<div class="decision-box">
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:12px">
        <span style="font-size:1.8rem">{"🚨" if is_threat else "✅"}</span>
        <div>
            <div style="font-size:1.15rem;font-weight:800;color:{pc}">{pred}</div>
            <span class="ev-sev {sev_cls.get(sev,'sev-low')}">{sev}</span>
        </div>
    </div>
    <div style="font-size:.75rem;color:#94a3b8;margin-bottom:4px">Confidence: {conf*100:.1f}%</div>
    <div class="conf-bar-bg"><div class="conf-bar" style="width:{conf*100:.0f}%;background:{bar_color}"></div></div>
    <div style="font-size:.62rem;color:#475569;margin-top:8px;font-family:'JetBrains Mono',monospace">
        Event: {eid[:24]}… | TX: {tx}…
    </div>
</div>
""", unsafe_allow_html=True)

        # Feature importance explanation
        st.markdown("#### 🔍 Top 5 Contributing Features")
        st.caption("These features had the most influence on the model's classification:")

        atk = st.session_state.sim_type or pred
        feats = FEATURE_IMPORTANCE.get(atk, FEATURE_IMPORTANCE["Normal"])
        feat_html = ""
        for fname, imp, reason in feats:
            bar_w = int(imp * 500)
            feat_html += f"""
<div class="feat-row">
    <div class="feat-name">{fname}</div>
    <div class="feat-bar-bg"><div class="feat-bar" style="width:{bar_w}px;max-width:100%"></div></div>
    <div class="feat-reason">{reason}</div>
</div>"""
        st.markdown(feat_html, unsafe_allow_html=True)

        # Summary explanation
        explanations = {
            "DDoS": "The AI detected abnormally high byte rates and oversized backward packets — consistent with a volumetric flood designed to overwhelm the server.",
            "Port Scan": "Extremely short flow durations with high packet rates and zero payload — the hallmark of automated port discovery probing for open services.",
            "Brute Force": "Multiple short connections with push flags and small consistent payloads — matches the pattern of automated credential-stuffing software.",
            "Normal": "All features fall within expected ranges for regular web browsing — no anomalous patterns detected.",
        }
        exp = explanations.get(pred, "Anomalous traffic pattern detected by the model.")
        icon = "🚨" if is_threat else "💡"
        st.info(f"{icon} **AI Reasoning:** {exp}")

    else:
        st.markdown("""
<div class="decision-box" style="text-align:center;padding:40px">
    <div style="font-size:2rem;margin-bottom:8px">🧠</div>
    <div style="font-size:.9rem;color:#64748b">Select a behaviour profile and click <strong>Run Simulation</strong> to see the AI's analysis.</div>
</div>""", unsafe_allow_html=True)

st.divider()

# ═══════════════════════════════════════════════════════════════
# SECTION 4  — MONITORING DASHBOARD (Charts + Event Log)
# ═══════════════════════════════════════════════════════════════

st.markdown("## 📊 Monitoring Dashboard")
st.caption("Live statistics and event log from the detection system.")

chart_col, log_col = st.columns([1, 1])

with chart_col:
    # Refresh stats
    chart_stats = api_get("stats") if api_online else mock_stats()
    if chart_stats:
        by_type = chart_stats.get("by_type", {})

        # Bar chart: counts by type
        if by_type:
            type_df = pd.DataFrame(list(by_type.items()), columns=["Type", "Count"])
            color_map_chart = {"Normal": "#22c55e", "DDoS": "#ef4444", "Port Scan": "#f59e0b", "Brute Force": "#f97316"}
            fig_type = px.bar(
                type_df, x="Type", y="Count",
                color="Type",
                color_discrete_map=color_map_chart,
                title="Events by Classification",
            )
            fig_type.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#94a3b8",
                showlegend=False,
                margin=dict(t=40, b=20, l=20, r=20),
                height=280,
            )
            st.plotly_chart(fig_type, width="stretch")

        # Severity breakdown (pie)
        sev_counts = {"Low": 0, "Medium": 0, "High": 0, "Critical": 0}
        events_for_sev = api_get("events?limit=50") if api_online else mock_events()
        if events_for_sev:
            for ev in events_for_sev:
                s = ev.get("severity", "Low")
                if s in sev_counts:
                    sev_counts[s] += 1

        sev_df = pd.DataFrame(list(sev_counts.items()), columns=["Severity", "Count"])
        sev_df = sev_df[sev_df["Count"] > 0]
        if not sev_df.empty:
            sev_color_map = {"Low": "#22c55e", "Medium": "#f59e0b", "High": "#ef4444", "Critical": "#dc2626"}
            fig_sev = px.pie(
                sev_df, names="Severity", values="Count",
                color="Severity",
                color_discrete_map=sev_color_map,
                title="Severity Distribution",
                hole=0.4,
            )
            fig_sev.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#94a3b8",
                margin=dict(t=40, b=20, l=20, r=20),
                height=280,
            )
            st.plotly_chart(fig_sev, width="stretch")

with log_col:
    st.markdown("#### 📋 Recent Events")
    events = api_get("events?limit=20") if api_online else mock_events()
    if events:
        for ev in events:
            pred = ev.get("prediction", "?")
            sev = ev.get("severity", "Low")
            ts = ev.get("timestamp", "")
            eid = ev.get("event_id", "")
            is_t = pred != "Normal"
            pred_cls = "danger" if is_t else "safe"
            sev_cls_map = {"Low": "sev-low", "Medium": "sev-medium", "High": "sev-high", "Critical": "sev-critical"}

            # Parse time
            t = "—"
            if ts:
                try:
                    t = str(ts).split("T")[1][:8] if "T" in str(ts) else str(ts)[-8:]
                except Exception:
                    t = "—"

            st.markdown(f"""
<div class="event-card">
    <div class="ev-time">{t}</div>
    <div class="ev-pred {pred_cls}">{"🚨" if is_t else "✅"} {pred}</div>
    <div style="flex:1"></div>
    <div class="ev-sev {sev_cls_map.get(sev,'sev-low')}">{sev}</div>
    <div class="ev-id">{eid[:16]}…</div>
</div>""", unsafe_allow_html=True)
    else:
        st.info("No events yet. Run a simulation to generate data!")

st.divider()

# ═══════════════════════════════════════════════════════════════
# SECTION 5 + 6  — VERIFICATION + TAMPER DEMO
# ═══════════════════════════════════════════════════════════════

st.markdown("## 🔗 Integrity Verification & Tamper Demo")
st.caption("Verify event integrity — and simulate a database breach to see how hashing catches tampering.")

vr_col, tamper_col = st.columns([1, 1])

with vr_col:
    st.markdown("#### ✅ Verify an Event")

    # Quick-pick dropdown
    if events:
        event_ids = [ev.get("event_id", "") for ev in events[:10]]
        pick = st.selectbox("Select event:", ["(paste manually)"] + event_ids)
        verify_eid = pick if pick != "(paste manually)" else st.text_input("Paste Event ID:")
    else:
        verify_eid = st.text_input("Event ID:")

    verify_go = st.button("🔍 Verify Integrity", type="primary", width="stretch")
    verify_ph = st.empty()

    if verify_go and verify_eid:
        with st.spinner("Comparing hashes…"):
            res = api_get(f"verify/{verify_eid}") if api_online else {"status": "VERIFIED", "chain_hash": hashlib.sha256(verify_eid.encode()).hexdigest()}
            time.sleep(0.3)

        if res:
            status = res.get("status", "")
            if status == "VERIFIED":
                verify_ph.markdown(f"""
<div class="verify-box verify-ok">
    <div style="font-size:1.3rem">✅</div>
    <div style="font-size:.9rem;font-weight:700;color:#22c55e;margin-top:4px">VERIFIED — Data Intact</div>
    <div style="font-size:.72rem;color:#94a3b8;margin-top:4px">
        The stored hash matches the computed hash. <strong>No tampering detected.</strong>
    </div>
    <div style="font-size:.58rem;color:#475569;margin-top:6px;font-family:'JetBrains Mono',monospace">
        Hash: {str(res.get('chain_hash','?'))[:44]}…
    </div>
</div>""", unsafe_allow_html=True)
            elif status == "TAMPERED":
                verify_ph.markdown(f"""
<div class="verify-box verify-bad">
    <div style="font-size:1.3rem">🚨</div>
    <div style="font-size:.9rem;font-weight:700;color:#ef4444;margin-top:4px">TAMPERED — Hash Mismatch!</div>
    <div style="font-size:.72rem;color:#fca5a5;margin-top:4px">
        <strong>The data has been modified!</strong> The recomputed hash does not match the original.
    </div>
    <div style="font-size:.55rem;color:#64748b;margin-top:8px;font-family:'JetBrains Mono',monospace;background:rgba(239,68,68,.05);padding:8px;border-radius:8px">
        Original:  {str(res.get('stored_hash','?'))[:44]}…<br>
        Recomputed: {str(res.get('chain_hash','?'))[:44]}…<br>
        <span style="color:#ef4444">⚠ INTEGRITY COMPROMISED</span>
    </div>
</div>""", unsafe_allow_html=True)
            else:
                verify_ph.markdown(f"""
<div class="verify-box verify-warn">
    <div style="font-size:1.3rem">⚠️</div>
    <div style="font-size:.9rem;font-weight:700;color:#f59e0b;margin-top:4px">{status}</div>
    <div style="font-size:.72rem;color:#94a3b8;margin-top:4px">{res.get('detail', 'No additional information.')}</div>
</div>""", unsafe_allow_html=True)
        else:
            verify_ph.error("Event not found or API unreachable.")
    elif verify_go:
        verify_ph.warning("Select or paste an Event ID first.")

with tamper_col:
    st.markdown("#### 💀 Tamper Simulation")
    st.caption("Simulate a hacker modifying the database to hide evidence.")

    tamper_go = st.button("💀 Simulate Database Hack", type="secondary", width="stretch")
    tamper_ph = st.empty()

    if tamper_go and verify_eid and api_online:
        # Step 1 narration
        tamper_ph.markdown("""
<div class="narration" style="background:rgba(239,68,68,.06);border:1px solid #ef4444">
    <div class="narration-title" style="color:#ef4444">💀 Step 1 — Attacker gains DB access</div>
    <div class="narration-body">The attacker has obtained MongoDB credentials and is connecting...</div>
</div>""", unsafe_allow_html=True)
        time.sleep(1.0)

        # Step 2 narration
        tamper_ph.markdown("""
<div class="narration" style="background:rgba(239,68,68,.06);border:1px solid #ef4444">
    <div class="narration-title" style="color:#ef4444">💀 Step 2 — Modifying database record</div>
    <div class="narration-body">
        Changing prediction to hide the attack...<br>
        <code style="font-size:.65rem;color:#f87171">db.events.updateOne({prediction: "Normal"})</code>
    </div>
</div>""", unsafe_allow_html=True)
        time.sleep(1.0)

        # Actually tamper via API
        tres = api_post(f"tamper/{verify_eid}", {})
        if tres:
            orig = tres.get("original_prediction", "?")
            new = tres.get("tampered_prediction", "?")
            tamper_ph.markdown(f"""
<div class="narration" style="background:rgba(239,68,68,.12);border:2px solid #ef4444">
    <div style="font-size:1rem;font-weight:800;color:#ef4444">💀 Database Modified!</div>
    <div style="font-size:.82rem;color:#fca5a5;margin-top:8px">
        <strong>Before:</strong> <code>{orig}</code> → <strong>After:</strong> <code>{new}</code>
    </div>
    <div style="font-size:.72rem;color:#94a3b8;margin-top:10px;padding:10px;background:rgba(30,41,59,.5);border-radius:8px">
        💡 Now click <strong>🔍 Verify Integrity</strong> on the left to see the hash mismatch!<br>
        <span style="color:#ef4444">The original hash won't match → 🚨 TAMPERED</span>
    </div>
</div>""", unsafe_allow_html=True)
        else:
            tamper_ph.error("Tamper failed. Check backend.")
    elif tamper_go and not verify_eid:
        tamper_ph.warning("Select an event ID first (on the left).")
    elif tamper_go and not api_online:
        tamper_ph.warning("Tamper demo requires a live backend connection.")

    # How it works explanation
    st.divider()
    st.markdown("#### 💡 Why This Matters")
    st.markdown("""
<div style="font-size:.72rem;color:#94a3b8;line-height:1.7">
<strong>Problem:</strong> An attacker who breaches the database can modify logs to hide evidence.<br><br>
<strong>Solution:</strong> Each event is hashed (SHA-256) at creation and stored immutably.<br><br>
<strong>Verification:</strong><br>
1. Recompute hash from current DB data<br>
2. Compare with hash stored at creation<br>
3. ✅ Match → data untampered<br>
4. 🚨 Mismatch → record modified!<br><br>
<em>👆 Try it: Select event → "💀 Simulate Database Hack" → "🔍 Verify Integrity"</em>
</div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# FOOTER
# ═══════════════════════════════════════════════════════════════

st.divider()
st.caption("CyberGuard AI v3.0 — Educational Defensive Security Dashboard | Random Forest + MongoDB + Ethereum | CICIDS2017 Dataset")
