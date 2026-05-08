"""
Shared configuration and constants for the Streamlit application.
Contains project metadata, behaviour profiles, and feature importance data.
"""

import os

# ── API Configuration ──
API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000")

# ── Project Metadata ──
PROJECT_TITLE = "Cloud-Based Cyber Threat Detection Using Blockchain and AI"
STUDENT_NAME = "Ayush Thakkar"
STUDENT_ID = "2653063"
SUPERVISOR = "Salma Soofiyan"

# ── Behaviour Profiles (from CICIDS2017 dataset) ──
# Maps traffic types to their display info and feature characteristics.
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

# ── Feature Importance (pre-computed from Random Forest model) ──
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

# ── AI Reasoning Explanations ──
AI_EXPLANATIONS = {
    "DDoS": "The AI detected abnormally high byte rates and oversized backward packets — consistent with a volumetric flood designed to overwhelm the server.",
    "Port Scan": "Extremely short flow durations with high packet rates and zero payload — the hallmark of automated port discovery probing for open services.",
    "Brute Force": "Multiple short connections with push flags and small consistent payloads — matches the pattern of automated credential-stuffing software.",
    "Normal": "All features fall within expected ranges for regular web browsing — no anomalous patterns detected.",
}
