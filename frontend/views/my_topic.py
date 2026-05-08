"""
My Topic Page — Explains the dissertation topic and research motivation.
Covers cloud-based threat detection, AI role, blockchain role, and dataset choice.
"""

import streamlit as st
from components.footer import render_footer


def render():
    """Render the My Topic page."""

    st.markdown("# 📖 My Topic")
    st.markdown("### Cloud-Based Cyber Threat Detection Using Blockchain and AI")
    st.caption("Understanding the research problem, approach, and motivation.")

    st.divider()

    # ── Section 1: Cloud-Based Cyber Threat Detection ──
    st.markdown("## ☁️ Cloud-Based Cyber Threat Detection")
    st.markdown("""
As organisations increasingly migrate their infrastructure to cloud environments, 
the volume and sophistication of cyber attacks have grown dramatically. Traditional 
rule-based intrusion detection systems (IDS) struggle to keep pace with:

- **Zero-day attacks** that have no known signature
- **High-volume traffic** that overwhelms manual analysis
- **Evolving tactics** used by advanced persistent threats (APTs)

Cloud-based detection systems offer scalability, centralised monitoring, and the 
ability to leverage modern AI/ML models for real-time threat classification.
    """)

    st.divider()

    # ── Section 2: Role of AI ──
    st.markdown("## 🧠 Role of AI in Attack Detection")
    st.markdown("""
This project uses a **Random Forest Classifier** — an ensemble machine learning model 
that aggregates the decisions of 100 individual decision trees to classify network traffic.

**Why Random Forest?**
- **High accuracy** on tabular/structured data like network flow features
- **Interpretable** — feature importance reveals which attributes drive each classification
- **Robust** — resistant to overfitting, handles noisy real-world data well
- **Fast inference** — suitable for real-time detection in production

**How it works in this system:**
1. Network traffic is captured and converted into **77 numerical features** (packet sizes, 
   flow durations, flag counts, etc.)
2. The feature vector is sent to the trained model via a **REST API**
3. The model votes across 100 trees and returns a classification: **Normal**, **DDoS**, 
   **Brute Force**, or **Port Scan**
4. A confidence score indicates how certain the model is about its prediction
    """)

    st.divider()

    # ── Section 3: Role of Blockchain ──
    st.markdown("## 🔗 Role of Blockchain in Secure Logging")
    st.markdown("""
A critical weakness in traditional security systems is that **attackers who breach the 
database can modify or delete detection logs** to hide evidence of their intrusion.

This project addresses this problem using **blockchain-based integrity verification**:

- MongoDB is used as the primary database for storing detection records, analytics, and dashboard data.
- Blockchain is used as a secondary immutable log to verify that stored records were not altered later.
- When a threat is detected, a **SHA-256 hash** of the event data is computed
- This hash is recorded on an **Ethereum smart contract** — making it immutable
- During verification, the hash is recomputed from the current database record 
  and compared with the blockchain hash
- **If the hashes match** → the data is intact ✅
- **If they differ** → the record has been tampered with 🚨

This provides a **tamper-proof audit trail** that forensic investigators can trust, 
even if the database itself has been compromised.
    """)

    st.divider()

    # ── Section 4: Why CICIDS2017 ──
    st.markdown("## 📊 Why CICIDS2017 Dataset?")
    st.markdown("""
The **Canadian Institute for Cybersecurity Intrusion Detection System 2017 (CICIDS2017)** 
dataset was selected for this project because:

| Criterion | CICIDS2017 |
|---|---|
| **Recency** | Created in 2017 — more representative of modern attacks than older datasets (KDD'99, NSL-KDD) |
| **Realism** | Generated from real network traffic in a controlled environment |
| **Labelled** | Every flow is labelled as benign or one of 14 specific attack types |
| **Feature-rich** | 77 extracted flow-level features covering timing, volume, flags, and more |
| **Diversity** | Includes DDoS, Brute Force, Port Scan, Web Attacks, Infiltration, and Botnet |
| **Academically recognised** | Widely cited in IDS research (1800+ citations) |

For this project, we focus on the three most common and demonstrable attack types: 
**DDoS**, **Brute Force**, and **Port Scan**.
    """)

    # ── Footer ──
    render_footer()
