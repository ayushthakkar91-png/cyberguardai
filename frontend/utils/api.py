"""
API helper functions for communicating with the FastAPI backend.
Includes mock-data fallback for when the backend is offline.
"""

import os
import json
import random
import hashlib
import time
from datetime import datetime

import streamlit as st
import requests

from utils.config import API_BASE_URL

# ── Path to the CICIDS2017 feature vectors file ──
VECTORS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "attack_vectors.json",
)


@st.cache_data
def load_vectors():
    """Load pre-extracted feature vectors from the CICIDS2017 dataset."""
    if os.path.exists(VECTORS_FILE):
        with open(VECTORS_FILE) as f:
            return json.load(f)
    return None


# Load vectors once at import time
ATTACK_DATA = load_vectors()
FEATURE_NAMES = ATTACK_DATA.get("features_order", []) if ATTACK_DATA else []


# ── HTTP Helpers ──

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


def check_api_health() -> bool:
    """Check if the backend API is online."""
    return api_get("") is not None


# ── Feature Vector Generation ──

def generate_feature_vector(profile_key: str) -> list:
    """
    Generate a realistic feature vector for the given behaviour profile.
    Uses real templates from CICIDS2017 if available, otherwise creates
    a synthetic vector based on known statistical distributions.
    """
    if ATTACK_DATA:
        templates = ATTACK_DATA.get(profile_key, ATTACK_DATA.get("Normal", []))
        if templates:
            base = random.choice(templates)
            # Add tiny noise (1%) so each run is unique
            return [v * random.uniform(0.99, 1.01) if v != 0 else 0 for v in base]

    # Fallback: synthetic 77-feature vector
    if profile_key == "Normal":
        return [random.uniform(0, 1e6)] + [random.uniform(0, 20) for _ in range(76)]
    elif profile_key == "DDoS":
        return [random.uniform(1e5, 1e7)] + [random.uniform(50, 500) for _ in range(76)]
    elif profile_key == "Brute Force":
        return [random.uniform(100, 1000)] + [random.uniform(1, 30) for _ in range(76)]
    else:  # Port Scan
        return [random.uniform(20, 100)] + [random.uniform(0, 10) for _ in range(76)]


# ── Mock Data (used when backend is offline) ──

def mock_predict(profile_key: str) -> dict:
    """Generate a mock prediction response."""
    labels = {"Normal": "Normal", "DDoS": "DDoS", "Brute Force": "Brute Force", "Port Scan": "Port Scan"}
    sevs = {"Normal": "Low", "DDoS": "Critical", "Brute Force": "High", "Port Scan": "Medium"}
    return {
        "event_id": f"mock-{hashlib.md5(str(time.time()).encode()).hexdigest()[:12]}",
        "prediction": labels.get(profile_key, "Normal"),
        "confidence": round(random.uniform(0.85, 0.99), 4),
        "severity": sevs.get(profile_key, "Low"),
        "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=40))}",
    }


def mock_events() -> list:
    """Generate mock events for the event timeline."""
    types = ["Normal", "DDoS", "Port Scan", "Brute Force"]
    sevs = {"Normal": "Low", "DDoS": "Critical", "Port Scan": "Medium", "Brute Force": "High"}
    evts = []
    for i in range(15):
        t = random.choice(types)
        evts.append({
            "event_id": f"mock-{hashlib.md5(str(i + time.time()).encode()).hexdigest()[:12]}",
            "timestamp": datetime.utcnow().isoformat(),
            "prediction": t,
            "confidence": round(random.uniform(0.7, 0.99), 4),
            "severity": sevs[t],
        })
    return evts


def mock_stats() -> dict:
    """Generate mock statistics."""
    return {
        "total_events": random.randint(50, 200),
        "by_type": {
            "Normal": random.randint(30, 100),
            "DDoS": random.randint(5, 30),
            "Port Scan": random.randint(3, 20),
            "Brute Force": random.randint(2, 15),
        },
    }
