"""
Detection Demo Page — The interactive heart of the dissertation demo.
Allows the user to select traffic profiles, run simulations with animated
pipeline flow, view AI decisions, and test blockchain integrity verification.
"""

import time
import hashlib

import streamlit as st

from components.footer import render_footer
from components.pipeline import build_pipeline_html, narration_html
from utils.config import PROFILES, FEATURE_IMPORTANCE, AI_EXPLANATIONS, API_BASE_URL
from utils.api import (
    api_get, api_post, check_api_health,
    generate_feature_vector, mock_predict, mock_events, mock_stats,
)


def render():
    """Render the Detection Demo page."""

    # ── Session state defaults ──
    defaults = {
        "sim_result": None,
        "sim_type": None,
        "animating": False,
        "demo_log": [],
        "api_online": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    st.markdown("# 🎮 Detection Demo")
    st.markdown("### Live Threat Detection Simulation")
    st.caption("Select a traffic profile, run the simulation, and watch the AI analyse the data in real-time.")

    st.divider()

    # ── API Health Check ──
    api_online = check_api_health()
    st.session_state.api_online = api_online
    if api_online:
        st.success("🟢 **Backend Online** — Connected to FastAPI at " + API_BASE_URL)
    else:
        st.warning("🔴 **Backend Offline** — Using mock data for demonstration")

    st.divider()

    # ═══════════════════════════════════════
    # SECTION 1 — PROFILE SELECTION + SIMULATION
    # ═══════════════════════════════════════

    st.markdown("## 📡 System Flow Pipeline")
    st.caption("Each stage lights up as data passes through the detection system.")

    # Pipeline and narration placeholders
    pipeline_ph = st.empty()
    narration_ph = st.empty()

    # Show current pipeline state
    sim = st.session_state.sim_result
    if sim and not st.session_state.animating:
        _p = sim.get("prediction", "?")
        pipeline_ph.markdown(build_pipeline_html(8, _p, _p != "Normal"), unsafe_allow_html=True)
    else:
        pipeline_ph.markdown(build_pipeline_html(0), unsafe_allow_html=True)

    st.divider()

    # ── Simulation Controls + AI Decision (side by side) ──
    sim_col, dec_col = st.columns([2, 3])

    with sim_col:
        st.markdown("### 🎯 Simulation Controls")
        st.caption("Choose a traffic pattern and click Run to simulate.")

        # Profile selection
        selected_profile = st.selectbox(
            "Select traffic profile:",
            list(PROFILES.keys()),
            format_func=lambda k: f"{PROFILES[k]['icon']} {PROFILES[k]['label']}",
        )
        st.caption(PROFILES[selected_profile]["desc"])

        # Run simulation button
        launch = st.button(
            f"▶  Run Simulation — {PROFILES[selected_profile]['label']}",
            type="primary",
            use_container_width=True,
        )

        if launch:
            _run_simulation(
                selected_profile, pipeline_ph, narration_ph, api_online
            )

        # Debug expander
        with st.expander("🔧 Debug: Last Simulation Result"):
            if st.session_state.sim_result:
                st.caption(f"Profile: {st.session_state.sim_type} | Features: 77 dimensions")
                st.json(st.session_state.sim_result)
            else:
                st.caption("No simulation run yet.")

    # ═══════════════════════════════════════
    # SECTION 2 — AI DECISION EXPLANATION
    # ═══════════════════════════════════════

    with dec_col:
        st.markdown("### 🧠 AI Decision Explanation")

        if st.session_state.sim_result:
            _render_decision(st.session_state.sim_result)
        else:
            st.markdown("""
<div class="decision-box" style="text-align:center;padding:40px">
    <div style="font-size:2rem;margin-bottom:8px">🧠</div>
    <div style="font-size:.9rem;color:#64748b">Select a traffic profile and click <strong>Run Simulation</strong> to see the AI's analysis.</div>
</div>""", unsafe_allow_html=True)

    st.divider()

    # ═══════════════════════════════════════
    # SECTION 3 — MONITORING + EVENTS
    # ═══════════════════════════════════════

    st.markdown("## 📊 Monitoring Dashboard")
    st.caption("Statistics and recent events from the detection system.")

    _render_monitoring(api_online)

    st.divider()

    # ═══════════════════════════════════════
    # SECTION 4 — INTEGRITY VERIFICATION
    # ═══════════════════════════════════════

    st.markdown("## 🔗 Integrity Verification & Tamper Demo")
    st.caption("Verify event integrity — or simulate a database breach to see how hashing catches tampering.")

    _render_verification(api_online)

    # ── Footer ──
    render_footer()


# ═══════════════════════════════════════════
# HELPER FUNCTIONS (private to this module)
# ═══════════════════════════════════════════

def _run_simulation(selected_profile, pipeline_ph, narration_ph, api_online):
    """Execute the animated simulation pipeline."""
    st.session_state.animating = True
    p = PROFILES[selected_profile]
    is_attack = selected_profile != "Normal"

    # Stage 1: Traffic Source
    pipeline_ph.markdown(build_pipeline_html(1), unsafe_allow_html=True)
    narration_ph.markdown(narration_html(
        "📡 Stage 1 — Traffic Source",
        f"<strong>{p['actor']}</strong> is {p['action']}",
        f"{'🔴 Suspicious pattern incoming...' if is_attack else '🟢 Legitimate traffic detected'}",
        "#2563eb",
    ), unsafe_allow_html=True)
    time.sleep(0.7)

    # Stage 2: Feature Extraction
    pipeline_ph.markdown(build_pipeline_html(2), unsafe_allow_html=True)
    narration_ph.markdown(narration_html(
        "🔢 Stage 2 — Feature Extraction",
        "Extracting 77 numerical features from the raw network packet...",
        p["feature_hints"],
        "#8b5cf6",
    ), unsafe_allow_html=True)
    time.sleep(0.9)

    # Stage 3: API Gateway
    pipeline_ph.markdown(build_pipeline_html(3), unsafe_allow_html=True)
    narration_ph.markdown(narration_html(
        "🌐 Stage 3 — FastAPI Gateway",
        "Feature vector sent to <code>POST /predict</code> endpoint.",
        f"Request → {API_BASE_URL}/predict  (77 features)",
        "#3b82f6",
    ), unsafe_allow_html=True)
    time.sleep(0.6)

    # Stage 4: ML Model (actual API call happens here)
    pipeline_ph.markdown(build_pipeline_html(4, "Analysing..."), unsafe_allow_html=True)
    border_c = "#ef4444" if is_attack else "#334155"
    narration_ph.markdown(narration_html(
        "🧠 Stage 4 — Random Forest Classifier",
        "100 decision trees are voting on this packet...",
        p["ai_check"],
        "#a78bfa" if not is_attack else "#fca5a5",
        border_c,
    ), unsafe_allow_html=True)

    features = generate_feature_vector(selected_profile)
    result = api_post("predict", {"features": features}) if api_online else None
    if not result:
        result = mock_predict(selected_profile)
    time.sleep(0.7)

    pred = result.get("prediction", "?")
    conf = result.get("confidence", 0)
    is_threat = pred != "Normal"
    threat_color = "#ef4444" if is_threat else "#22c55e"

    # Stage 5: Classification
    pipeline_ph.markdown(build_pipeline_html(5, pred, is_threat), unsafe_allow_html=True)
    narration_ph.markdown(narration_html(
        f"{'🚨' if is_threat else '✅'} Stage 5 — Classification: {pred} ({conf*100:.0f}%)",
        p["reason"],
        color=threat_color,
        border=threat_color,
    ), unsafe_allow_html=True)
    time.sleep(0.7)

    # Stage 6: Database
    eid = result.get("event_id", "?")
    pipeline_ph.markdown(build_pipeline_html(6, pred, is_threat), unsafe_allow_html=True)
    narration_ph.markdown(narration_html(
        "💾 Stage 6 — MongoDB Log",
        "Event record stored in the database for audit trail.",
        f"Event ID: {eid[:28]}…",
        "#2563eb",
    ), unsafe_allow_html=True)
    time.sleep(0.5)

    # Stage 7: Blockchain
    tx = str(result.get("tx_hash", "") or "")[:28]
    pipeline_ph.markdown(build_pipeline_html(7, pred, is_threat), unsafe_allow_html=True)
    narration_ph.markdown(narration_html(
        "🔗 Stage 7 — Blockchain Hash",
        "SHA-256 hash of event data recorded on Ethereum — tamper-proof evidence.",
        f"TX: {tx}…" if tx else "Blockchain logging disabled",
        "#fbbf24", "#fcd34d",
    ), unsafe_allow_html=True)
    time.sleep(0.5)

    # Stage 8: Verified (final)
    pipeline_ph.markdown(build_pipeline_html(8, pred, is_threat), unsafe_allow_html=True)
    if is_threat:
        narration_ph.markdown(f"""
<div class="narration" style="background:#fef2f2;border:2px solid #dc2626">
    <div style="font-size:1rem;font-weight:800;color:#dc2626">🚨 THREAT DETECTED & LOGGED</div>
    <div style="font-size:.82rem;color:#991b1b;margin-top:6px">
        <strong>{p['actor']}</strong> — pattern classified as <strong>{pred}</strong> with {conf*100:.0f}% confidence.<br>
        Evidence permanently recorded for forensic analysis.
    </div>
</div>""", unsafe_allow_html=True)
    else:
        narration_ph.markdown(f"""
<div class="narration" style="background:#f0fdf4;border:2px solid #16a34a">
    <div style="font-size:1rem;font-weight:800;color:#16a34a">✅ TRAFFIC CLEARED</div>
    <div style="font-size:.82rem;color:#166534;margin-top:6px">
        <strong>{p['actor']}</strong> — normal activity confirmed with {conf*100:.0f}% confidence.
    </div>
</div>""", unsafe_allow_html=True)

    # Save result to session state
    st.session_state.sim_result = result
    st.session_state.sim_type = selected_profile
    st.session_state.demo_log.insert(0, result)
    if len(st.session_state.demo_log) > 50:
        st.session_state.demo_log = st.session_state.demo_log[:50]
    st.session_state.animating = False


def _render_decision(result):
    """Render the AI decision explanation panel."""
    pred = result.get("prediction", "?")
    conf = result.get("confidence", 0)
    sev = result.get("severity", "Low")
    eid = result.get("event_id", "?")
    tx = str(result.get("tx_hash", "") or "")[:28]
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

    # Feature importance
    st.markdown("#### 🔍 Top 5 Contributing Features")
    st.caption("Features that most influenced the model's classification:")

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

    # Explanation text
    exp = AI_EXPLANATIONS.get(pred, "Anomalous traffic pattern detected by the model.")
    icon = "🚨" if is_threat else "💡"
    st.info(f"{icon} **AI Reasoning:** {exp}")


def _render_monitoring(api_online):
    """Render the monitoring dashboard with charts and event log."""
    import pandas as pd
    import plotly.express as px

    chart_col, log_col = st.columns([1, 1])

    with chart_col:
        stats = api_get("stats") if api_online else mock_stats()
        if stats:
            by_type = stats.get("by_type", {})
            total = stats.get("total_events", 0)
            normal_count = by_type.get("Normal", 0)
            threat_count = total - normal_count

            # KPI metrics
            m1, m2, m3 = st.columns(3)
            m1.metric("Total Scanned", f"{total:,}")
            m2.metric("Threats Found", f"{threat_count:,}")
            m3.metric("Clean Traffic", f"{normal_count:,}")

            # Bar chart
            if by_type:
                type_df = pd.DataFrame(list(by_type.items()), columns=["Type", "Count"])
                color_map_chart = {"Normal": "#22c55e", "DDoS": "#ef4444", "Port Scan": "#f59e0b", "Brute Force": "#f97316"}
                fig = px.bar(type_df, x="Type", y="Count", color="Type",
                             color_discrete_map=color_map_chart, title="Events by Classification")
                fig.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#94a3b8", showlegend=False,
                    margin=dict(t=40, b=20, l=20, r=20), height=280,
                )
                st.plotly_chart(fig, use_container_width=True)

    with log_col:
        st.markdown("#### 📋 Recent Events")
        events = api_get("events?limit=15") if api_online else mock_events()
        if events:
            for ev in events[:10]:
                pred = ev.get("prediction", "?")
                sev = ev.get("severity", "Low")
                ts = ev.get("timestamp", "")
                eid = ev.get("event_id", "")
                is_t = pred != "Normal"
                pred_cls = "danger" if is_t else "safe"
                sev_cls_map = {"Low": "sev-low", "Medium": "sev-medium", "High": "sev-high", "Critical": "sev-critical"}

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


def _render_verification(api_online):
    """Render the integrity verification and tamper demo section."""
    vr_col, tamper_col = st.columns([1, 1])

    # Get events for the dropdown
    events = api_get("events?limit=10") if api_online else mock_events()

    with vr_col:
        st.markdown("#### ✅ Verify an Event")

        if events:
            event_ids = [ev.get("event_id", "") for ev in events[:10]]
            pick = st.selectbox("Select event:", ["(paste manually)"] + event_ids)
            verify_eid = pick if pick != "(paste manually)" else st.text_input("Paste Event ID:")
        else:
            verify_eid = st.text_input("Event ID:")

        verify_go = st.button("🔍 Verify Integrity", type="primary", use_container_width=True)
        verify_ph = st.empty()

        if verify_go and verify_eid:
            with st.spinner("Comparing hashes…"):
                if api_online:
                    res = api_get(f"verify/{verify_eid}")
                else:
                    res = {"status": "VERIFIED", "chain_hash": hashlib.sha256(verify_eid.encode()).hexdigest()}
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

        tamper_go = st.button("💀 Simulate Database Hack", use_container_width=True)
        tamper_ph = st.empty()

        if tamper_go and verify_eid and api_online:
            tamper_ph.markdown("""
<div class="narration" style="background:rgba(239,68,68,.06);border:1px solid #ef4444">
    <div class="narration-title" style="color:#ef4444">💀 Step 1 — Attacker gains DB access</div>
    <div class="narration-body">The attacker has obtained MongoDB credentials and is connecting...</div>
</div>""", unsafe_allow_html=True)
            time.sleep(1.0)

            tamper_ph.markdown("""
<div class="narration" style="background:rgba(239,68,68,.06);border:1px solid #ef4444">
    <div class="narration-title" style="color:#ef4444">💀 Step 2 — Modifying database record</div>
    <div class="narration-body">
        Changing prediction to hide the attack...<br>
        <code style="font-size:.65rem;color:#f87171">db.events.updateOne({prediction: "Normal"})</code>
    </div>
</div>""", unsafe_allow_html=True)
            time.sleep(1.0)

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

        # Why it matters section
        st.divider()
        st.markdown("#### 💡 Why This Matters")
        st.markdown("""
**Problem:** An attacker who breaches the database can modify logs to hide evidence.

**Solution:** Each event is hashed (SHA-256) at creation and stored immutably.

**Verification:**
1. Recompute hash from current DB data
2. Compare with hash stored at creation
3. ✅ Match → data untampered
4. 🚨 Mismatch → record modified!

*👆 Try it: Select event → "💀 Simulate Database Hack" → "🔍 Verify Integrity"*
        """)
