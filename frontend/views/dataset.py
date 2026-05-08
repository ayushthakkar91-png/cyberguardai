"""
Dataset Page — Describes the CICIDS2017 dataset, why it was chosen,
and the specific attack types used in this project.
"""

import streamlit as st
from components.footer import render_footer
from utils.api import FEATURE_NAMES


def render():
    """Render the Dataset page."""

    st.markdown("# 📊 Dataset")
    st.markdown("### CICIDS2017 — Canadian Institute for Cybersecurity IDS Dataset")
    st.caption("Understanding the data that trains and evaluates the detection model.")

    st.divider()

    # ── What is CICIDS2017? ──
    st.markdown("## 📋 What is CICIDS2017?")
    st.markdown("""
The **CICIDS2017** dataset was created by the Canadian Institute for Cybersecurity at the 
University of New Brunswick. It is one of the most widely used benchmark datasets for 
intrusion detection system research.

**Key Facts:**
- **Generated**: July 2017, over 5 days of traffic capture
- **Size**: ~2.8 million labelled network flows
- **Features**: 77 flow-level features extracted using CICFlowMeter
- **Labels**: Benign + 14 attack categories
- **Format**: CSV files, one per day of capture
- **Citations**: 1800+ academic papers
    """)

    st.divider()

    # ── Why is it appropriate? ──
    st.markdown("## ✅ Why CICIDS2017 is Appropriate for This Project")

    why_col1, why_col2 = st.columns(2)

    with why_col1:
        st.markdown("""
<div class="info-card">
    <div style="font-weight:700; color:#16a34a; margin-bottom:6px;">✅ Modern & Realistic</div>
    <div style="font-size:.82rem; color:#64748b;">Unlike KDD'99 (1999) or NSL-KDD (2009), 
    CICIDS2017 reflects modern network protocols and attack methods.</div>
</div>
        """, unsafe_allow_html=True)

        st.markdown("""
<div class="info-card">
    <div style="font-weight:700; color:#16a34a; margin-bottom:6px;">✅ Rich Feature Set</div>
    <div style="font-size:.82rem; color:#64748b;">77 features covering packet sizes, flow 
    timing, TCP flags, and payload statistics — ideal for ML classification.</div>
</div>
        """, unsafe_allow_html=True)

    with why_col2:
        st.markdown("""
<div class="info-card">
    <div style="font-weight:700; color:#16a34a; margin-bottom:6px;">✅ Properly Labelled</div>
    <div style="font-size:.82rem; color:#64748b;">Every flow is labelled as benign or a 
    specific attack type, enabling supervised learning.</div>
</div>
        """, unsafe_allow_html=True)

        st.markdown("""
<div class="info-card">
    <div style="font-weight:700; color:#16a34a; margin-bottom:6px;">✅ Academically Validated</div>
    <div style="font-size:.82rem; color:#64748b;">Widely cited in IDS research, providing 
    a strong baseline for comparison with prior work.</div>
</div>
        """, unsafe_allow_html=True)

    st.divider()

    # ── Attacks Used ──
    st.markdown("## ⚔️ Attack Types Used in This Project")
    st.markdown("""
From the 14 attack categories in CICIDS2017, this project focuses on **three** that are 
most common in real-world cloud environments and most demonstrable in a live demo:
    """)

    st.markdown("""
| Attack Type | Description | Real-World Example | Severity |
|---|---|---|---|
| **🔴 DDoS** | Distributed Denial of Service — floods a server with massive traffic to make it unavailable | Mirai Botnet, Cloudflare attacks | Critical |
| **🟠 Brute Force** | Repeated login attempts with different credentials to guess passwords | SSH/FTP credential stuffing, Hydra tool | High |
| **🟡 Port Scan** | Probing a target's ports to discover open services and vulnerabilities | Nmap reconnaissance, Shodan scans | Medium |
    """)

    st.markdown("""
These three attacks cover a range of severity levels and produce distinctive traffic 
patterns that the AI model can learn to differentiate from normal activity.
    """)

    st.divider()

    # ── Feature List ──
    st.markdown("## 🔢 Features Used (77 Total)")
    st.caption("The full list of network flow features extracted from each traffic sample:")

    if FEATURE_NAMES:
        # Display in a compact 3-column layout
        cols = st.columns(3)
        for i, fname in enumerate(FEATURE_NAMES):
            with cols[i % 3]:
                st.markdown(f"` {i+1}. ` {fname}")
    else:
        st.info("Feature list not available — ensure `attack_vectors.json` is present in the project root.")

    # ── Footer ──
    render_footer()
