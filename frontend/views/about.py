"""
About Page — Student information, supervisor details, and project summary.
"""

import streamlit as st
from components.footer import render_footer
from utils.config import PROJECT_TITLE, STUDENT_NAME, STUDENT_ID, SUPERVISOR


def render():
    """Render the About page."""

    st.markdown("# 👤 About")
    st.markdown(f"### {PROJECT_TITLE}")
    st.caption("Project information and acknowledgements.")

    st.divider()

    # ── Student Information ──
    st.markdown("## 🎓 Student Information")

    st.markdown(f"""
<div class="section-card">
    <table style="width:100%; font-size:0.95rem; color:#1e293b;">
        <tr>
            <td style="padding:8px 16px; font-weight:600; color:#64748b; width:180px;">Student Name</td>
            <td style="padding:8px 16px;">{STUDENT_NAME}</td>
        </tr>
        <tr>
            <td style="padding:8px 16px; font-weight:600; color:#64748b;">Student ID</td>
            <td style="padding:8px 16px;">{STUDENT_ID}</td>
        </tr>
        <tr>
            <td style="padding:8px 16px; font-weight:600; color:#64748b;">Supervisor</td>
            <td style="padding:8px 16px;">{SUPERVISOR}</td>
        </tr>
        <tr>
            <td style="padding:8px 16px; font-weight:600; color:#64748b;">Programme</td>
            <td style="padding:8px 16px;">BSc Computer Science</td>
        </tr>
        <tr>
            <td style="padding:8px 16px; font-weight:600; color:#64748b;">University</td>
            <td style="padding:8px 16px;">University of East London</td>
        </tr>
        <tr>
            <td style="padding:8px 16px; font-weight:600; color:#64748b;">Project Type</td>
            <td style="padding:8px 16px;">Dissertation</td>
        </tr>
    </table>
</div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── Project Summary ──
    st.markdown("## 📋 Project Summary")
    st.markdown("""
This dissertation project presents a **cloud-based cyber threat detection system** that 
integrates **artificial intelligence** and **blockchain technology** for secure, real-time 
network intrusion detection.

**Core Contributions:**

1. **AI-Powered Detection** — A Random Forest Classifier trained on the CICIDS2017 dataset 
   that classifies network traffic into Normal, DDoS, Brute Force, and Port Scan categories 
   with **98.47% accuracy**.

2. **Blockchain Integrity** — An Ethereum-based logging mechanism that stores SHA-256 hashes 
   of detection events in a smart contract, providing a tamper-proof audit trail for 
   forensic investigation.

3. **End-to-End Pipeline** — A complete microservices architecture using FastAPI, MongoDB, 
   and Streamlit that demonstrates real-time threat detection from packet capture to 
   dashboard visualisation.

4. **Interactive Demo** — A Streamlit-based interface that allows stakeholders to simulate 
   different attack scenarios, observe the AI's decision-making process, and verify 
   data integrity through blockchain hash comparison.
    """)

    st.divider()

    # ── Technologies Used ──
    st.markdown("## 🛠️ Technologies Used")

    tech_col1, tech_col2 = st.columns(2)

    with tech_col1:
        st.markdown("""
| Component | Technology |
|---|---|
| **Frontend** | Streamlit, Plotly |
| **Backend API** | FastAPI (Python) |
| **ML Model** | scikit-learn (Random Forest) |
| **Dataset** | CICIDS2017 |
        """)

    with tech_col2:
        st.markdown("""
| Component | Technology |
|---|---|
| **Database** | MongoDB |
| **Blockchain** | Ethereum (Solidity) |
| **Dev Blockchain** | Hardhat |
| **Web3 Integration** | Web3.py |
        """)

    st.divider()

    # ── Acknowledgements ──
    st.markdown("## 🙏 Acknowledgements")
    st.markdown(f"""
Special thanks to **{SUPERVISOR}** for supervision and guidance throughout this project.

The CICIDS2017 dataset was provided by the **Canadian Institute for Cybersecurity** at the 
University of New Brunswick.
    """)

    # ── Footer ──
    render_footer()
