"""
CyberGuard Traffic Simulator
=============================
Sends REAL attack patterns (extracted from CICIDS2017 training data)
to the AI engine so the dashboard shows actual threat detections.

Usage:
    python test_simulation.py              # 20 mixed packets
    python test_simulation.py --count 30   # 30 mixed packets
    python test_simulation.py --attack ddos --count 10   # 10 DDoS only
    python test_simulation.py --demo       # Live demo mode (continuous)
"""

import requests, random, time, argparse, json, os, sys

# Fix Windows console encoding
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

API = "http://127.0.0.1:8000/predict"
VECTORS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attack_vectors.json")

# Load real attack vectors extracted from CICIDS2017
if os.path.exists(VECTORS_FILE):
    with open(VECTORS_FILE) as f:
        DATA = json.load(f)
    FEATURE_ORDER = DATA.get("features_order", [])
    TEMPLATES = {
        "Normal":      DATA.get("Normal", []),
        "DDoS":        DATA.get("DDoS", []),
        "Port Scan":   DATA.get("Port Scan", []),
        "Brute Force": DATA.get("Brute Force", []),
    }
else:
    print("ERROR: attack_vectors.json not found. Run the vector extraction script first.")
    sys.exit(1)

LABELS = {
    "Normal":      "🟢 Normal Traffic",
    "DDoS":        "🔴 DDoS Flood Attack",
    "Port Scan":   "🟡 Port Scan (Recon)",
    "Brute Force": "🟠 Brute Force Login",
}

def add_noise(vec, noise=0.05):
    """Add small noise so each packet is slightly different."""
    return [v * random.uniform(1 - noise, 1 + noise) if v != 0 else 0 for v in vec]

def send(features, label):
    try:
        r = requests.post(API, json={"features": features}, timeout=5)
        d = r.json()
        pred = d.get("prediction", "?")
        conf = d.get("confidence", 0)
        tx   = str(d.get("tx_hash", ""))[:16]
        icon = "✅" if pred == "Normal" else "🚨"
        print(f"  {icon}  Sent {label:<25s} → AI: {pred:<12s} ({conf:.0%})  tx: {tx}...")
    except Exception as e:
        print(f"  ❌  Error: {e}")

def pick_vector(attack_type):
    templates = TEMPLATES.get(attack_type, [])
    if not templates:
        return [0.0] * len(FEATURE_ORDER)
    return add_noise(random.choice(templates))

def run_mixed(count, delay):
    print(f"  Sending {count} mixed packets...\n")
    for i in range(count):
        choice = random.choices(
            ["Normal", "DDoS", "Port Scan", "Brute Force"],
            weights=[30, 35, 20, 15]
        )[0]
        vec = pick_vector(choice)
        send(vec, LABELS[choice])
        time.sleep(delay)

def run_single(attack_type, count, delay):
    label = LABELS.get(attack_type, attack_type)
    print(f"  Sending {count} × {label}...\n")
    for i in range(count):
        vec = pick_vector(attack_type)
        send(vec, label)
        time.sleep(delay)

def run_demo():
    """Live demo: continuously sends waves of attacks with narration."""
    print("  🎬 LIVE DEMO MODE — Press Ctrl+C to stop\n")
    wave = 0
    scenarios = [
        ("Normal",      5, "📡 Normal user browsing the website..."),
        ("DDoS",        8, "🔴 ALERT! DDoS flood attack detected — thousands of packets per second!"),
        ("Normal",      3, "📡 Traffic returns to normal..."),
        ("Brute Force", 6, "🟠 ALERT! Someone is trying to guess the admin password (Brute Force)!"),
        ("Normal",      2, "📡 Normal traffic resumes..."),
        ("Port Scan",   5, "🟡 ALERT! A hacker is scanning your network ports for vulnerabilities!"),
        ("Normal",      3, "📡 All clear — system back to normal."),
    ]
    
    while True:
        wave += 1
        print(f"\n{'='*60}")
        print(f"  📺 Demo Wave {wave}")
        print(f"{'='*60}")
        
        for attack_type, count, narrative in scenarios:
            print(f"\n  {narrative}")
            time.sleep(1)
            for i in range(count):
                vec = pick_vector(attack_type)
                send(vec, LABELS[attack_type])
                time.sleep(0.5)
        
        print(f"\n  🔄 Restarting demo in 5 seconds... (Ctrl+C to stop)")
        time.sleep(5)

def main():
    parser = argparse.ArgumentParser(description="CyberGuard Traffic Simulator")
    parser.add_argument("--count",  type=int, default=20)
    parser.add_argument("--attack", type=str, default="mixed",
                        choices=["mixed","Normal","DDoS","Port Scan","Brute Force"])
    parser.add_argument("--delay",  type=float, default=0.3)
    parser.add_argument("--demo",   action="store_true", help="Run continuous live demo")
    args = parser.parse_args()

    print("=" * 60)
    print("  🛡️  CyberGuard Traffic Simulator")
    print("=" * 60)

    try:
        if args.demo:
            run_demo()
        elif args.attack == "mixed":
            run_mixed(args.count, args.delay)
        else:
            run_single(args.attack, args.count, args.delay)
    except KeyboardInterrupt:
        print("\n\n  ⏹️  Stopped.")

    print("-" * 60)
    print("  ✅ Done! Check the Dashboard at http://localhost:8501")
    print("=" * 60)

if __name__ == "__main__":
    main()
