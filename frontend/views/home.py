"""
Home Page — Landing page for the dissertation demo.
Shows project title, overview, objectives, and quick links to other sections.
"""

import streamlit as st
from components.footer import render_footer
from utils.config import PROJECT_TITLE


def render():
    """Render the Home page."""

    # ── Hero Section ──
    st.markdown("# 🛡️ CyberGuard AI")
    st.markdown(f"### {PROJECT_TITLE}")
    st.caption("BSc Computer Science — University of East London — Dissertation Project")

    st.divider()

    # ── Project Overview ──
    st.markdown("## 📋 Project Overview")
    st.markdown("""
This project demonstrates an **end-to-end cloud-based cyber threat detection system** that combines:

- **Artificial Intelligence (Random Forest Classifier)** for real-time traffic classification
- **Blockchain (Ethereum Smart Contracts)** for tamper-proof evidence logging
- **CICIDS2017 Dataset** — a modern, labelled intrusion detection benchmark

The system analyses network traffic, classifies it as benign or malicious, and permanently 
logs all detection events to ensure forensic integrity.
    """)

    st.divider()

    # ── Key Objectives ──
    st.markdown("## 🎯 Key Objectives")

    obj_col1, obj_col2 = st.columns(2)

    with obj_col1:
        st.markdown("""
<div class="info-card">
    <div style="font-size:1.3rem; margin-bottom:6px;">🧠</div>
    <div style="font-weight:700; color:#1e293b; margin-bottom:4px;">AI-Powered Detection</div>
    <div style="font-size:.82rem; color:#64748b;">Train and deploy a Random Forest model to classify network traffic into Normal, DDoS, Brute Force, and Port Scan categories.</div>
</div>
        """, unsafe_allow_html=True)

        st.markdown("""
<div class="info-card">
    <div style="font-size:1.3rem; margin-bottom:6px;">📊</div>
    <div style="font-weight:700; color:#1e293b; margin-bottom:4px;">CICIDS2017 Dataset</div>
    <div style="font-size:.82rem; color:#64748b;">Use a realistic, modern benchmark dataset with 77 network flow features and real attack scenarios.</div>
</div>
        """, unsafe_allow_html=True)

    with obj_col2:
        st.markdown("""
<div class="info-card">
    <div style="font-size:1.3rem; margin-bottom:6px;">🔗</div>
    <div style="font-weight:700; color:#1e293b; margin-bottom:4px;">Blockchain Integrity</div>
    <div style="font-size:.82rem; color:#64748b;">Record SHA-256 hashes of detection events on Ethereum to prevent log tampering by attackers.</div>
</div>
        """, unsafe_allow_html=True)

        st.markdown("""
<div class="info-card">
    <div style="font-size:1.3rem; margin-bottom:6px;">☁️</div>
    <div style="font-weight:700; color:#1e293b; margin-bottom:4px;">Cloud-Ready Architecture</div>
    <div style="font-size:.82rem; color:#64748b;">A microservices design using FastAPI, MongoDB, and Streamlit that is easy to deploy and scale.</div>
</div>
        """, unsafe_allow_html=True)

    # ── Footer ──
    render_footer()
