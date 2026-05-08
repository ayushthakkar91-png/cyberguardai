import streamlit as st
import requests
import pandas as pd
import time
import json
import os
import random

# ══════════════════════════════════════════
# CONFIG
# ══════════════════════════════════════════
API = "http://127.0.0.1:8000"
VECTORS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attack_vectors.json")
st.set_page_config(page_title="CyberGuard AI", page_icon="🛡️", layout="wide")

@st.cache_data
def load_vectors():
    if os.path.exists(VECTORS_FILE):
        with open(VECTORS_FILE) as f:
            return json.load(f)
    return None

ATTACK_DATA = load_vectors()
FEATURE_NAMES = ATTACK_DATA.get("features_order", []) if ATTACK_DATA else []

# Session state init
for key in ["sim_result", "sim_stage", "sim_type"]:
    if key not in st.session_state:
        st.session_state[key] = None
if "demo_log" not in st.session_state:
    st.session_state.demo_log = []
if "animating" not in st.session_state:
    st.session_state.animating = False

# Feature importance (pre-computed from Random Forest model — top features per attack)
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

# ══════════════════════════════════════════
# CSS — Dark Cybersecurity Theme
# ══════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* Global overrides for dark cyber theme */
.stApp {
    font-family: 'Inter', sans-serif !important;
}

/* Pipeline flow */
@keyframes glow { 0%,100%{box-shadow:0 0 8px rgba(6,182,212,.3)} 50%{box-shadow:0 0 20px rgba(6,182,212,.6)} }
@keyframes pulseNode { 0%,100%{transform:scale(1)} 50%{transform:scale(1.05)} }
@keyframes moveParticle { 0%{left:0;opacity:0} 20%{opacity:1} 80%{opacity:1} 100%{left:100%;opacity:0} }
@keyframes fadeInUp { 0%{opacity:0;transform:translateY(12px)} 100%{opacity:1;transform:translateY(0)} }
@keyframes slideIn { 0%{opacity:0;transform:translateX(-10px)} 100%{opacity:1;transform:translateX(0)} }

.pipeline-container {
    display:flex; align-items:center; justify-content:center;
    gap:0; padding:24px 12px; margin:16px 0;
    background:linear-gradient(135deg,#0f172a,#1e1b4b);
    border-radius:20px; border:1px solid #334155;
    overflow-x:auto;
}
.pipe-node {
    display:flex; flex-direction:column; align-items:center; justify-content:center;
    min-width:90px; padding:14px 8px; border-radius:16px;
    background:rgba(30,41,59,.8); border:2px solid #334155;
    transition:all .4s ease; position:relative;
}
.pipe-node .p-icon { font-size:1.6rem; margin-bottom:4px; }
.pipe-node .p-label { font-size:.65rem; font-weight:700; color:#94a3b8; text-align:center; }
.pipe-node .p-sub { font-size:.55rem; color:#64748b; text-align:center; margin-top:2px; }

.pipe-node.active {
    border-color:#06b6d4; background:rgba(6,182,212,.1);
    animation:glow 1.5s infinite;
}
.pipe-node.active .p-label { color:#06b6d4; }
.pipe-node.done {
    border-color:#22c55e; background:rgba(34,197,94,.08);
}
.pipe-node.done .p-label { color:#22c55e; }
.pipe-node.threat {
    border-color:#ef4444; background:rgba(239,68,68,.08);
    animation:glow 1s infinite;
}
.pipe-node.threat .p-label { color:#ef4444; }

.pipe-arrow {
    font-size:.9rem; color:#334155; margin:0 3px;
    min-width:20px; text-align:center;
}
.pipe-arrow.lit { color:#06b6d4; }
.pipe-arrow.threat-lit { color:#ef4444; }

/* Profile cards */
.profile-card {
    background:rgba(30,41,59,.6); border:2px solid #334155; border-radius:14px;
    padding:14px 16px; margin:6px 0; cursor:pointer;
    transition:all .3s ease;
}
.profile-card:hover { border-color:#8b5cf6; background:rgba(139,92,246,.08); }
.profile-card.selected { border-color:#8b5cf6; background:rgba(139,92,246,.12); }
.profile-card .pc-name { font-size:.9rem; font-weight:700; color:#e2e8f0; }
.profile-card .pc-desc { font-size:.72rem; color:#94a3b8; margin-top:2px; }

/* Decision panel */
.decision-box {
    background:linear-gradient(135deg,#0f172a,#1a1a2e);
    border-radius:16px; padding:20px; border:1px solid #334155;
    animation:fadeInUp .5s ease-out;
}
.conf-bar-bg { background:#1e293b; height:12px; border-radius:8px; overflow:hidden; margin:6px 0; }
.conf-bar { height:100%; border-radius:8px; transition:width 1s ease-out; }
.conf-bar-green { background:linear-gradient(90deg,#22c55e,#4ade80); }
.conf-bar-red { background:linear-gradient(90deg,#ef4444,#f87171); }
.conf-bar-yellow { background:linear-gradient(90deg,#f59e0b,#fbbf24); }

.feat-row {
    display:flex; align-items:center; gap:8px;
    padding:8px 12px; margin:4px 0; border-radius:10px;
    background:rgba(30,41,59,.5); border:1px solid #1e293b;
    animation:slideIn .4s ease-out;
}
.feat-name { font-size:.75rem; font-weight:600; color:#8b5cf6; min-width:180px; }
.feat-bar-bg { flex:1; height:8px; background:#1e293b; border-radius:4px; overflow:hidden; }
.feat-bar { height:100%; background:linear-gradient(90deg,#8b5cf6,#a78bfa); border-radius:4px; }
.feat-reason { font-size:.65rem; color:#94a3b8; min-width:180px; text-align:right; }

/* Event cards */
.event-card {
    background:rgba(30,41,59,.6); border:1px solid #334155; border-radius:12px;
    padding:12px 16px; margin:6px 0; animation:fadeInUp .3s ease-out;
    display:flex; align-items:center; gap:12px;
}
.ev-time { font-size:.7rem; color:#64748b; min-width:70px; }
.ev-pred { font-size:.8rem; font-weight:700; }
.ev-pred.safe { color:#22c55e; }
.ev-pred.danger { color:#ef4444; }
.ev-sev { font-size:.65rem; padding:2px 8px; border-radius:6px; font-weight:600; }
.sev-low { background:rgba(34,197,94,.15); color:#22c55e; }
.sev-medium { background:rgba(245,158,11,.15); color:#f59e0b; }
.sev-high { background:rgba(239,68,68,.15); color:#ef4444; }
.sev-critical { background:rgba(239,68,68,.3); color:#fca5a5; }
.ev-id { font-size:.6rem; color:#475569; font-family:monospace; }

/* Verify result */
.verify-box { border-radius:14px; padding:16px; animation:fadeInUp .4s ease-out; }
.verify-ok { background:rgba(34,197,94,.1); border:1px solid #22c55e; }
.verify-bad { background:rgba(239,68,68,.1); border:1px solid #ef4444; }
.verify-warn { background:rgba(245,158,11,.1); border:1px solid #f59e0b; }

/* Stat cards */
.stat-card {
    background:linear-gradient(135deg,rgba(30,41,59,.8),rgba(15,23,42,.9));
    border:1px solid #334155; border-radius:14px; padding:16px; text-align:center;
}
.stat-val { font-size:1.6rem; font-weight:800; color:#e2e8f0; }
.stat-label { font-size:.72rem; color:#64748b; margin-top:2px; }

/* Override streamlit metric */
div[data-testid="metric-container"] {
    background:rgba(30,41,59,.5) !important;
    border:1px solid #334155 !important; border-radius:14px !important;
    padding:16px !important;
}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════
def api(path):
    try:
        r = requests.get(f"{API}/{path}", timeout=3)
        return r.json() if r.ok else None
    except Exception:
        return None

def send_attack(attack_type):
    if not ATTACK_DATA: return None
    templates = ATTACK_DATA.get(attack_type, [])
    if not templates: return None
    vec = random.choice(templates)
    vec = [v * random.uniform(0.99, 1.01) if v != 0 else 0 for v in vec]
    try:
        r = requests.post(f"{API}/predict", json={"features": vec}, timeout=5)
        return r.json() if r.ok else None
    except Exception:
        return None

def build_pipeline_html(stage=0, pred="?", is_threat=False):
    nodes = [
        ("📡", "Traffic Source", "Network packet"),
        ("🔢", "Feature Extract", "77 features"),
        ("🌐", "API Gateway", "POST /predict"),
        ("🧠", "AI Model", "Random Forest"),
        ("🏷", "Classification", pred),
        ("💾", "Database", "MongoDB"),
        ("🔗", "Blockchain", "Ethereum hash"),
    ]
    html = '<div class="pipeline-container">'
    for i, (icon, label, sub) in enumerate(nodes):
        if i > 0:
            acls = ""
            if i <= stage:
                acls = "threat-lit" if (is_threat and i >= 4) else "lit"
            html += f'<div class="pipe-arrow {acls}">▸▸</div>'
        cls = ""
        if i < stage: cls = "threat" if (is_threat and i >= 4) else "done"
        elif i == stage: cls = "active"
        display_sub = sub
        if i == 4 and stage >= 4: display_sub = pred
        html += f'''<div class="pipe-node {cls}">
            <div class="p-icon">{icon}</div>
            <div class="p-label">{label}</div>
            <div class="p-sub">{display_sub}</div>
        </div>'''
    html += '</div>'
    return html

# ══════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🛡️ CyberGuard AI")
    st.caption("Educational Security Dashboard")
    st.divider()
    ok = api("stats")
    st.markdown("🟢 **System Online**" if ok else "🔴 **System Offline**")
    st.divider()
    auto_refresh = st.toggle("Auto-refresh", value=False)
    if auto_refresh:
        refresh_sec = st.slider("Interval (sec)", 5, 60, 10)
    st.divider()
    st.markdown("""
    **How to use:**
    1. Pick a traffic profile
    2. Click **Simulate**
    3. Watch the pipeline animate
    4. Read the AI's decision
    5. Verify on blockchain
    """)
    st.divider()
    st.caption("v2.0 · RF + Ethereum · CICIDS2017")

# ══════════════════════════════════════════
# HEADER + STATS
# ══════════════════════════════════════════
st.markdown("# 🛡️ CyberGuard AI — Threat Intelligence")
st.caption("An educational visualization of how AI-based intrusion detection works.")

stats = api("stats")
if not stats:
    st.error("⚠️ Backend offline. Run `python run_backend.py` first.")
    if st.button("🔄 Retry"): st.rerun()
    st.stop()

total = stats.get("total_events", 0)
by_type = stats.get("by_type", {})
normal = by_type.get("Normal", 0)
threats = total - normal
rate = (threats / total * 100) if total else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Scanned", f"{total:,}")
k2.metric("Threats Detected", f"{threats:,}", delta="⚠ Alert" if threats else "✓ Clear", delta_color="inverse")
k3.metric("Clean Traffic", f"{normal:,}")
k4.metric("Threat Rate", f"{rate:.1f}%")

st.divider()

# ══════════════════════════════════════════
# SECTION 1 — ANIMATED PIPELINE
# ══════════════════════════════════════════
st.markdown("## 📡 System Pipeline")
st.caption("Watch data flow through each stage of the detection system.")

# Pipeline placeholder — will be animated when Simulate is clicked
pipeline_placeholder = st.empty()
status_placeholder = st.empty()

# Show current state
sim = st.session_state.sim_result
if sim and not st.session_state.animating:
    pred = sim.get("prediction", "?")
    is_threat = pred != "Normal"
    pipeline_placeholder.markdown(build_pipeline_html(7, pred, is_threat), unsafe_allow_html=True)
else:
    pipeline_placeholder.markdown(build_pipeline_html(0, "?", False), unsafe_allow_html=True)

st.divider()

# ══════════════════════════════════════════
# SECTION 2 — SIMULATION + SECTION 3 — DECISION
# ══════════════════════════════════════════
sim_col, dec_col = st.columns([2, 3])

with sim_col:
    st.markdown("## 🎮 Simulation Controls")
    st.caption("Select a traffic profile and simulate it against the AI model.")

    profiles = {
        "Normal": ("🟢 Normal User Activity", "Regular web browsing and file downloads"),
        "DDoS": ("🔴 High Traffic Burst (DDoS)", "Massive packet flood to overwhelm the server"),
        "Brute Force": ("🟠 Repeated Login Attempts", "Automated password guessing attack"),
        "Port Scan": ("🟡 Port Probing Behavior", "Scanning for open ports and vulnerabilities"),
    }

    selected = st.radio(
        "Traffic Profile:",
        list(profiles.keys()),
        format_func=lambda x: profiles[x][0],
        index=0,
    )
    st.caption(profiles[selected][1])
    
    launch = st.button("▶  Simulate Traffic", type="primary", use_container_width=True)

    if launch:
        st.session_state.animating = True

        # Context per attack type
        scenarios = {
            "Normal": {
                "actor": "👤 Regular User",
                "action": "browsing website normally",
                "feature_hints": "Flow Duration: 2.5M μs | Packets: 10 | Bytes/s: 31K — typical browsing",
                "ai_check": "Checking packet rate, flow duration, payload size... all within normal range",
                "reason": "Normal byte rate, standard packet sizes, sustained connection — looks like regular web browsing.",
            },
            "DDoS": {
                "actor": "💀 Hacker (using LOIC tool)",
                "action": "flooding server with 10,000+ packets/sec",
                "feature_hints": "Bwd Pkt Len Max: 7,215 | Flow Bytes/s: 68K | Total Bwd: 11,607 — abnormally huge!",
                "ai_check": "⚠ Extremely high backward packet length! Massive byte rate! Checking amplification patterns...",
                "reason": "Abnormally large backward packets + extreme byte rate = volumetric flood attack (DDoS).",
            },
            "Brute Force": {
                "actor": "💀 Hacker (using Hydra tool)",
                "action": "trying passwords: admin123, password1, qwerty...",
                "feature_hints": "Fwd PSH Flags: 1 | Flow Duration: 228 μs | Fwd Pkt Len: 14 — rapid tiny login attempts",
                "ai_check": "⚠ Push flags set! Very short connections! Small consistent payloads — automated tool detected!",
                "reason": "PSH flags + tiny payloads + rapid reconnections = automated password guessing (Brute Force).",
            },
            "Port Scan": {
                "actor": "💀 Hacker (using Nmap tool)",
                "action": "probing ports 22, 80, 443, 3306, 8080...",
                "feature_hints": "Flow Duration: 44 μs | Total Fwd Pkts: 1 | Pkt Len Mean: 2.0 — micro-probe, no payload",
                "ai_check": "⚠ Extremely short flow! Single packet! No payload! Classic SYN scan pattern detected!",
                "reason": "Microsecond flows + single SYN per port + no data = automated port scanner (Nmap).",
            },
        }
        ctx = scenarios.get(selected, scenarios["Normal"])
        is_attack = selected != "Normal"

        # ── STAGE 1: Traffic Source ──
        pipeline_placeholder.markdown(build_pipeline_html(1, "?", False), unsafe_allow_html=True)
        status_placeholder.markdown(f"""
<div style="background:rgba(30,41,59,.8);border:1px solid #334155;border-radius:12px;padding:14px;animation:fadeInUp .3s ease-out">
    <div style="font-size:.85rem;font-weight:700;color:#06b6d4">📡 Stage 1 — Traffic Source</div>
    <div style="font-size:.78rem;color:#e2e8f0;margin-top:6px"><strong>{ctx['actor']}</strong> is {ctx['action']}</div>
    <div style="font-size:.65rem;color:#64748b;margin-top:4px">{'🔴 Malicious traffic incoming...' if is_attack else '🟢 Legitimate traffic detected'}</div>
</div>""", unsafe_allow_html=True)
        time.sleep(0.8)

        # ── STAGE 2: Feature Extraction ──
        pipeline_placeholder.markdown(build_pipeline_html(2, "?", False), unsafe_allow_html=True)
        status_placeholder.markdown(f"""
<div style="background:rgba(30,41,59,.8);border:1px solid #334155;border-radius:12px;padding:14px;animation:fadeInUp .3s ease-out">
    <div style="font-size:.85rem;font-weight:700;color:#8b5cf6">🔢 Stage 2 — Feature Extraction</div>
    <div style="font-size:.78rem;color:#e2e8f0;margin-top:6px">Extracting 77 features from the network packet...</div>
    <div style="font-size:.7rem;color:#a78bfa;margin-top:6px;font-family:monospace;background:rgba(139,92,246,.08);padding:8px;border-radius:8px">
        {ctx['feature_hints']}
    </div>
</div>""", unsafe_allow_html=True)
        time.sleep(1.0)

        # ── STAGE 3: API Gateway ──
        pipeline_placeholder.markdown(build_pipeline_html(3, "?", False), unsafe_allow_html=True)
        status_placeholder.markdown(f"""
<div style="background:rgba(30,41,59,.8);border:1px solid #334155;border-radius:12px;padding:14px;animation:fadeInUp .3s ease-out">
    <div style="font-size:.85rem;font-weight:700;color:#3b82f6">🌐 Stage 3 — API Gateway</div>
    <div style="font-size:.78rem;color:#e2e8f0;margin-top:6px">Sending feature vector to <code>POST /predict</code></div>
    <div style="font-size:.65rem;color:#64748b;margin-top:4px">Request received by FastAPI server at 127.0.0.1:8000</div>
</div>""", unsafe_allow_html=True)
        time.sleep(0.7)

        # ── STAGE 4: AI Model (actual API call) ──
        pipeline_placeholder.markdown(build_pipeline_html(4, "Analyzing...", False), unsafe_allow_html=True)
        status_placeholder.markdown(f"""
<div style="background:rgba(30,41,59,.8);border:1px solid {'#ef4444' if is_attack else '#334155'};border-radius:12px;padding:14px;animation:fadeInUp .3s ease-out">
    <div style="font-size:.85rem;font-weight:700;color:#a78bfa">🧠 Stage 4 — AI Model (Random Forest)</div>
    <div style="font-size:.78rem;color:#e2e8f0;margin-top:6px">100 decision trees are voting on this packet...</div>
    <div style="font-size:.7rem;color:{'#fca5a5' if is_attack else '#94a3b8'};margin-top:6px;font-family:monospace;background:rgba({'239,68,68' if is_attack else '139,92,246'},.08);padding:8px;border-radius:8px">
        {ctx['ai_check']}
    </div>
</div>""", unsafe_allow_html=True)
        result = send_attack(selected)
        time.sleep(0.8)

        if result:
            pred = result.get("prediction", "?")
            conf = result.get("confidence", 0)
            is_threat = pred != "Normal"

            # ── STAGE 5: Classification ──
            pipeline_placeholder.markdown(build_pipeline_html(5, pred, is_threat), unsafe_allow_html=True)
            threat_color = "#ef4444" if is_threat else "#22c55e"
            status_placeholder.markdown(f"""
<div style="background:rgba({'239,68,68' if is_threat else '34,197,94'},.08);border:1px solid {threat_color};border-radius:12px;padding:14px;animation:fadeInUp .3s ease-out">
    <div style="font-size:.85rem;font-weight:700;color:{threat_color}">{'🚨' if is_threat else '✅'} Stage 5 — Classification: {pred} ({conf*100:.0f}%)</div>
    <div style="font-size:.78rem;color:#e2e8f0;margin-top:6px">{ctx['reason']}</div>
</div>""", unsafe_allow_html=True)
            time.sleep(0.8)

            # ── STAGE 6: Database ──
            pipeline_placeholder.markdown(build_pipeline_html(6, pred, is_threat), unsafe_allow_html=True)
            eid = result.get("event_id", "?")
            status_placeholder.markdown(f"""
<div style="background:rgba(30,41,59,.8);border:1px solid #334155;border-radius:12px;padding:14px;animation:fadeInUp .3s ease-out">
    <div style="font-size:.85rem;font-weight:700;color:#06b6d4">💾 Stage 6 — Database Log</div>
    <div style="font-size:.78rem;color:#e2e8f0;margin-top:6px">Event stored in MongoDB</div>
    <div style="font-size:.65rem;color:#64748b;margin-top:4px;font-family:monospace">Event ID: {eid[:24]}…</div>
</div>""", unsafe_allow_html=True)
            time.sleep(0.6)

            # ── STAGE 7: Blockchain ──
            pipeline_placeholder.markdown(build_pipeline_html(7, pred, is_threat), unsafe_allow_html=True)
            tx = str(result.get("tx_hash", ""))[:24]
            status_placeholder.markdown(f"""
<div style="background:rgba(30,41,59,.8);border:1px solid #fcd34d;border-radius:12px;padding:14px;animation:fadeInUp .3s ease-out">
    <div style="font-size:.85rem;font-weight:700;color:#fbbf24">🔗 Stage 7 — Blockchain Record</div>
    <div style="font-size:.78rem;color:#e2e8f0;margin-top:6px">SHA-256 hash recorded on Ethereum — tamper-proof evidence</div>
    <div style="font-size:.65rem;color:#64748b;margin-top:4px;font-family:monospace">TX: {tx}…</div>
</div>""", unsafe_allow_html=True)
            time.sleep(0.6)

            # ── FINAL SUMMARY ──
            if is_threat:
                status_placeholder.markdown(f"""
<div style="background:rgba(239,68,68,.12);border:2px solid #ef4444;border-radius:14px;padding:16px;animation:fadeInUp .3s ease-out">
    <div style="font-size:1rem;font-weight:800;color:#ef4444">🚨 ATTACK BLOCKED & LOGGED</div>
    <div style="font-size:.85rem;color:#fca5a5;margin-top:6px">
        <strong>{ctx['actor']}</strong> attempted <strong>{pred}</strong> — AI detected with <strong>{conf*100:.0f}%</strong> confidence.<br>
        Evidence permanently recorded on Ethereum blockchain.
    </div>
</div>""", unsafe_allow_html=True)
            else:
                status_placeholder.markdown(f"""
<div style="background:rgba(34,197,94,.12);border:2px solid #22c55e;border-radius:14px;padding:16px;animation:fadeInUp .3s ease-out">
    <div style="font-size:1rem;font-weight:800;color:#22c55e">✅ TRAFFIC ALLOWED</div>
    <div style="font-size:.85rem;color:#86efac;margin-top:6px">
        <strong>{ctx['actor']}</strong> — normal activity confirmed with <strong>{conf*100:.0f}%</strong> confidence.
    </div>
</div>""", unsafe_allow_html=True)

            st.session_state.sim_result = result
            st.session_state.sim_type = selected
            st.session_state.demo_log.insert(0, result)
            if len(st.session_state.demo_log) > 30:
                st.session_state.demo_log = st.session_state.demo_log[:30]
            st.session_state.animating = False
        else:
            status_placeholder.error("❌ Failed to reach API. Is backend running?")
            st.session_state.animating = False

with dec_col:
    st.markdown("## 🧠 Decision Explanation")
    
    if st.session_state.sim_result:
        r = st.session_state.sim_result
        pred = r.get("prediction", "?")
        conf = r.get("confidence", 0)
        sev = r.get("severity", "Low")
        eid = r.get("event_id", "?")
        tx = str(r.get("tx_hash", ""))[:24]
        is_threat = pred != "Normal"

        # Color mapping
        pred_colors = {"Normal": "#22c55e", "DDoS": "#ef4444", "Port Scan": "#f59e0b", "Brute Force": "#f97316"}
        sev_colors = {"Low": "sev-low", "Medium": "sev-medium", "High": "sev-high", "Critical": "sev-critical"}
        bar_cls = "conf-bar-green" if not is_threat else ("conf-bar-red" if conf > 0.7 else "conf-bar-yellow")

        pc = pred_colors.get(pred, "#94a3b8")

        st.markdown(f"""
<div class="decision-box">
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:12px">
        <span style="font-size:1.8rem">{"🚨" if is_threat else "✅"}</span>
        <div>
            <div style="font-size:1.1rem;font-weight:800;color:{pc}">{pred}</div>
            <span class="ev-sev {sev_colors.get(sev,'sev-low')}">{sev}</span>
        </div>
    </div>
    <div style="font-size:.75rem;color:#94a3b8;margin-bottom:4px">Confidence: {conf*100:.0f}%</div>
    <div class="conf-bar-bg"><div class="{bar_cls} conf-bar" style="width:{conf*100:.0f}%"></div></div>
    <div style="font-size:.65rem;color:#475569;margin-top:8px">
        Event: <code>{eid[:20]}…</code> | Blockchain: <code>{tx}…</code>
    </div>
</div>
""", unsafe_allow_html=True)

        # Feature importance
        st.markdown("#### 🔍 Why This Decision?")
        st.caption("Top features that influenced the AI's classification:")

        atk_type = st.session_state.sim_type or pred
        features = FEATURE_IMPORTANCE.get(atk_type, FEATURE_IMPORTANCE.get("Normal", []))

        feat_html = ""
        for fname, importance, reason in features:
            bar_w = int(importance * 500)
            feat_html += f"""
<div class="feat-row">
    <div class="feat-name">{fname}</div>
    <div class="feat-bar-bg"><div class="feat-bar" style="width:{bar_w}px;max-width:100%"></div></div>
    <div class="feat-reason">{reason}</div>
</div>"""

        st.markdown(feat_html, unsafe_allow_html=True)

        if is_threat:
            explanations = {
                "DDoS": "The AI detected an abnormally high byte rate and large backward packets — consistent with a volumetric flood attack designed to overwhelm the server.",
                "Port Scan": "Extremely short flow durations with high packet rates and no payload — the hallmark of an automated port scanner probing for vulnerabilities.",
                "Brute Force": "Multiple short connections with push flags and small consistent payloads — matches the pattern of an automated password-guessing tool like Hydra.",
            }
            exp = explanations.get(pred, "Anomalous traffic pattern detected.")
            st.info(f"💡 **AI Reasoning:** {exp}")
    else:
        st.markdown("""
<div class="decision-box" style="text-align:center;padding:40px">
    <div style="font-size:2rem;margin-bottom:8px">🧠</div>
    <div style="font-size:.9rem;color:#64748b">Select a traffic profile and click <strong>Simulate</strong> to see the AI's analysis.</div>
</div>""", unsafe_allow_html=True)

st.divider()

# ══════════════════════════════════════════
# SECTION 4 — EVENT TIMELINE  +  SECTION 5 — VERIFY
# ══════════════════════════════════════════
tl_col, vr_col = st.columns([3, 2])

with tl_col:
    st.markdown("## 📋 Event Timeline")
    st.caption("Recent events processed by the detection system.")

    events = api("events?limit=15")
    if events:
        for ev in events:
            pred = ev.get("prediction", "?")
            conf = ev.get("confidence", 0)
            sev = ev.get("severity", "Low")
            ts = ev.get("timestamp", "")
            eid = ev.get("event_id", "")
            is_t = pred != "Normal"
            pred_cls = "danger" if is_t else "safe"
            sev_cls = {
                "Low": "sev-low", "Medium": "sev-medium",
                "High": "sev-high", "Critical": "sev-critical"
            }.get(sev, "sev-low")

            # Format time
            if ts:
                try:
                    t = ts.split("T")[1][:8] if "T" in str(ts) else str(ts)[-8:]
                except Exception:
                    t = "—"
            else:
                t = "—"

            st.markdown(f"""
<div class="event-card">
    <div class="ev-time">{t}</div>
    <div class="ev-pred {pred_cls}">{"🚨" if is_t else "✅"} {pred}</div>
    <div style="flex:1"></div>
    <div class="ev-sev {sev_cls}">{sev}</div>
    <div class="ev-id">{eid[:16]}…</div>
</div>""", unsafe_allow_html=True)
    else:
        st.info("No events yet. Run a simulation to generate data!")

with vr_col:
    st.markdown("## 🔗 Integrity Verification")
    st.caption("Verify events & simulate database tampering.")

    # Quick-pick from recent events
    if events:
        event_ids = [ev.get("event_id", "") for ev in events[:8]]
        pick = st.selectbox("Pick an event:", ["(paste manually)"] + event_ids)
        if pick != "(paste manually)":
            verify_eid = pick
        else:
            verify_eid = st.text_input("Or paste Event ID:", placeholder="event-id-here…")
    else:
        verify_eid = st.text_input("Event ID:", placeholder="paste event ID…")

    # Two buttons side by side
    btn1, btn2 = st.columns(2)
    verify_go = btn1.button("✅ Verify", type="primary", use_container_width=True)
    tamper_go = btn2.button("💀 Hack DB", type="secondary", use_container_width=True)

    verify_result_placeholder = st.empty()

    # ── VERIFY FLOW ──
    if verify_go and verify_eid:
        with st.spinner("Comparing hashes…"):
            res = api(f"verify/{verify_eid}")
            time.sleep(0.3)

        if res:
            status = res.get("status", "")
            if status == "VERIFIED":
                verify_result_placeholder.markdown(f"""
<div class="verify-box verify-ok">
    <div style="font-size:1.4rem">✅</div>
    <div style="font-size:.95rem;font-weight:700;color:#22c55e;margin-top:4px">VERIFIED — Data Intact</div>
    <div style="font-size:.75rem;color:#94a3b8;margin-top:4px">
        The stored hash matches the computed hash.<br>
        <strong>Nobody has modified this record.</strong>
    </div>
    <div style="font-size:.6rem;color:#475569;margin-top:6px;font-family:monospace">
        Hash: {str(res.get('chain_hash','?'))[:40]}…
    </div>
</div>""", unsafe_allow_html=True)
            elif status == "TAMPERED":
                verify_result_placeholder.markdown(f"""
<div class="verify-box verify-bad">
    <div style="font-size:1.4rem">🚨</div>
    <div style="font-size:.95rem;font-weight:700;color:#ef4444;margin-top:4px">TAMPERED — Data Modified!</div>
    <div style="font-size:.75rem;color:#fca5a5;margin-top:4px">
        The hash does NOT match! <strong>Someone changed the database record!</strong><br>
        The original hash (stored at creation) no longer matches the re-computed hash.
    </div>
    <div style="font-size:.6rem;color:#64748b;margin-top:8px;font-family:monospace;background:rgba(239,68,68,.06);padding:8px;border-radius:8px">
        Original Hash: {str(res.get('stored_hash','?'))[:40]}…<br>
        Current Hash:  {str(res.get('chain_hash','?'))[:40]}…<br>
        <span style="color:#ef4444">⚠ MISMATCH — integrity compromised</span>
    </div>
</div>""", unsafe_allow_html=True)
            else:
                verify_result_placeholder.warning(f"Status: {status} — {res.get('detail', '')}")
        else:
            verify_result_placeholder.error("Event not found.")
    elif verify_go:
        verify_result_placeholder.warning("Select an event first.")

    # ── TAMPER FLOW (animated!) ──
    if tamper_go and verify_eid:
        tamper_placeholder = verify_result_placeholder

        # Step 1: Hacker narrative
        tamper_placeholder.markdown("""
<div style="background:rgba(239,68,68,.08);border:1px solid #ef4444;border-radius:12px;padding:14px;animation:fadeInUp .3s ease-out">
    <div style="font-size:.85rem;font-weight:700;color:#ef4444">💀 Step 1 — Hacker gains database access</div>
    <div style="font-size:.75rem;color:#fca5a5;margin-top:6px">
        The attacker has obtained MongoDB credentials and is connecting to the database...
    </div>
</div>""", unsafe_allow_html=True)
        time.sleep(1.0)

        # Step 2: Modifying record
        tamper_placeholder.markdown("""
<div style="background:rgba(239,68,68,.08);border:1px solid #ef4444;border-radius:12px;padding:14px;animation:fadeInUp .3s ease-out">
    <div style="font-size:.85rem;font-weight:700;color:#ef4444">💀 Step 2 — Modifying database record</div>
    <div style="font-size:.75rem;color:#fca5a5;margin-top:6px">
        Changing the prediction from <strong>"DDoS"</strong> → <strong>"Normal"</strong> to hide the attack...<br>
        <code style="font-size:.65rem;color:#f87171">db.events.updateOne(&#123;prediction: "Normal"&#125;)</code>
    </div>
</div>""", unsafe_allow_html=True)
        time.sleep(1.0)

        # Actually tamper via API
        try:
            tres = requests.post(f"{API}/tamper/{verify_eid}", timeout=5)
            tamper_result = tres.json() if tres.ok else None
        except Exception:
            tamper_result = None

        if tamper_result:
            orig = tamper_result.get("original_prediction", "?")
            new = tamper_result.get("tampered_prediction", "?")

            # Step 3: Done
            tamper_placeholder.markdown(f"""
<div style="background:rgba(239,68,68,.12);border:2px solid #ef4444;border-radius:14px;padding:16px;animation:fadeInUp .3s ease-out">
    <div style="font-size:1rem;font-weight:800;color:#ef4444">💀 Database Tampered!</div>
    <div style="font-size:.85rem;color:#fca5a5;margin-top:8px">
        <strong>Before:</strong> prediction = <code>{orig}</code><br>
        <strong>After:</strong>  prediction = <code>{new}</code>
    </div>
    <div style="font-size:.75rem;color:#94a3b8;margin-top:10px;padding:10px;background:rgba(30,41,59,.5);border-radius:8px">
        💡 <strong>Now click "✅ Verify" to see what happens!</strong><br>
        The stored hash was computed from the original data.<br>
        Since the data changed, the recomputed hash will NOT match →
        <span style="color:#ef4444">🚨 TAMPERED</span>
    </div>
</div>""", unsafe_allow_html=True)
        else:
            tamper_placeholder.error("Failed to tamper. Is backend running?")
    elif tamper_go:
        verify_result_placeholder.warning("Select an event first.")

    st.divider()
    st.markdown("#### 💡 Why Blockchain Matters")
    st.markdown("""
<div style="font-size:.75rem;color:#94a3b8;line-height:1.7">
<strong>The Problem:</strong> A hacker who breaches the database can modify records to hide evidence of an attack.<br><br>
<strong>The Solution:</strong> When each event is detected, we hash its data (SHA-256) and store the hash immutably.<br><br>
<strong>How Verification Works:</strong><br>
1. Re-compute hash from current database data<br>
2. Compare with hash stored at creation time<br>
3. ✅ Match → data is untampered<br>
4. 🚨 Mismatch → <strong>someone modified the record!</strong><br><br>
👆 <em>Try it! Pick an event → click "💀 Hack DB" → then click "✅ Verify"</em>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════
# AUTO-REFRESH
# ══════════════════════════════════════════
if auto_refresh:
    time.sleep(refresh_sec)
    st.rerun()
