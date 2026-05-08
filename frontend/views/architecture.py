"""
System Architecture Page — Visual diagram of the end-to-end detection pipeline.
Shows the flow from input traffic to final results with blockchain logging.
"""

import streamlit as st
from components.footer import render_footer


def render():
    """Render the System Architecture page."""

    st.markdown("# 🏗️ System Architecture")
    st.markdown("### End-to-End Detection Pipeline")
    st.caption("How data flows through the system — from raw network traffic to verified results.")

    st.divider()

    # ── Visual Flow Diagram ──
    st.markdown("## 📡 Data Flow Overview")

    flow_nodes = [
        ("📡", "Input Traffic", "Raw network packets captured from the cloud environment"),
        ("🔢", "Preprocessing", "Extract 77 flow-level features (duration, bytes, flags, etc.)"),
        ("🧠", "AI/ML Detection", "Random Forest Classifier with 100 decision trees"),
        ("🏷️", "Classification", "Normal, DDoS, Brute Force, or Port Scan"),
        ("🔗", "Blockchain Log", "SHA-256 hash stored on Ethereum smart contract"),
        ("📊", "Output/Results", "Dashboard with alerts, metrics, and verification"),
    ]

    # Build the flow diagram HTML
    flow_html = '<div class="arch-flow">'
    for i, (icon, label, desc) in enumerate(flow_nodes):
        if i > 0:
            flow_html += '<div class="arch-arrow">→</div>'
        flow_html += f'''
        <div class="arch-node">
            <div class="a-icon">{icon}</div>
            <div class="a-label">{label}</div>
            <div class="a-desc">{desc}</div>
        </div>'''
    flow_html += '</div>'

    st.markdown(flow_html, unsafe_allow_html=True)

    st.divider()

    # ── Detailed Stage Descriptions ──
    st.markdown("## 📝 Stage-by-Stage Breakdown")

    # Stage 1
    st.markdown("### 1️⃣ Input Traffic / Data Collection")
    st.markdown("""
    Network packets are captured from a cloud environment. In this project, we use 
    pre-extracted flow data from the **CICIDS2017** dataset, which simulates realistic 
    network conditions including both benign and malicious traffic patterns.
    """)

    # Stage 2
    st.markdown("### 2️⃣ Preprocessing & Feature Extraction")
    st.markdown("""
    Raw network flows are transformed into **77 numerical features** including:
    - **Flow-level**: duration, total packets, bytes per second
    - **Packet-level**: min/max/mean/std of packet lengths
    - **Flag-level**: SYN, PSH, ACK, FIN flag counts
    - **Timing**: inter-arrival times, active/idle periods
    
    These features are normalised and formatted as input to the ML model.
    """)

    # Stage 3
    st.markdown("### 3️⃣ AI/ML Detection (Random Forest)")
    st.markdown("""
    The feature vector is sent via a **FastAPI REST endpoint** (`POST /predict`) to 
    the trained Random Forest model. The model:
    - Passes the features through **100 decision trees**
    - Each tree votes on the classification
    - The majority vote determines the final prediction
    - A **confidence score** (0–100%) reflects the voting margin
    """)

    # Stage 4
    st.markdown("### 4️⃣ Threat Classification")
    st.markdown("""
    The model outputs one of four categories with an associated severity level:
    
    | Classification | Severity | Description |
    |---|---|---|
    | 🟢 Normal | Low | Legitimate user activity |
    | 🔴 DDoS | Critical | Distributed denial of service flood |
    | 🟠 Brute Force | High | Automated credential stuffing |
    | 🟡 Port Scan | Medium | Reconnaissance / port probing |
    """)

    # Stage 5
    st.markdown("### 5️⃣ Blockchain Logging")
    st.markdown("""
    After classification, the event data is:
    1. **Stored in MongoDB** — for querying and dashboard display
    2. **Hashed with SHA-256** — creating a unique fingerprint of the event
    3. **Recorded on Ethereum** — the hash is stored in a smart contract, 
       making it immutable and verifiable
    
    This dual-storage approach combines the **queryability of a database** with the 
    **immutability of blockchain**.
    """)

    # Stage 6
    st.markdown("### 6️⃣ Output / Results")
    st.markdown("""
    Results are presented through this **Streamlit dashboard** which provides:
    - **Real-time alerts** for detected threats
    - **Performance metrics** (accuracy, precision, recall, F1-score)
    - **Integrity verification** — compare current data hash with blockchain hash
    - **Tamper demonstration** — simulate a database breach and see how blockchain catches it
    """)

    st.divider()

    # ── Technology Stack ──
    st.markdown("## 🛠️ Technology Stack")

    tech_col1, tech_col2, tech_col3 = st.columns(3)

    with tech_col1:
        st.markdown("""
**Frontend**
- Streamlit (Python)
- Plotly (Charts)
- Custom HTML/CSS
        """)

    with tech_col2:
        st.markdown("""
**Backend**
- FastAPI (REST API)
- scikit-learn (ML)
- MongoDB (Database)
        """)

    with tech_col3:
        st.markdown("""
**Blockchain**
- Solidity (Smart Contract)
- Ethereum (Hardhat Node)
- Web3.py (Integration)
        """)

    # ── Footer ──
    render_footer()
