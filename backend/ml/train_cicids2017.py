import os
import glob
import joblib
import numpy as np
import pandas as pd
from loguru import logger
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) # backend/
DATA_DIR = os.path.join(BASE_DIR, "data")
ARTIFACTS_DIR = os.path.join(BASE_DIR, "ml", "artifacts")

os.makedirs(ARTIFACTS_DIR, exist_ok=True)

MODEL_PATH = os.path.join(ARTIFACTS_DIR, "rf_model.joblib")
FEATURES_PATH = os.path.join(ARTIFACTS_DIR, "feature_columns.joblib")

# Label Mapping
LABEL_MAP = {
    "BENIGN": "Normal",
    "DDoS": "DDoS",
    "DoS Hulk": "DDoS",
    "DoS GoldenEye": "DDoS",
    "DoS slowloris": "DDoS",
    "DoS Slowhttptest": "DDoS",
    "FTP-Patator": "Brute Force",
    "SSH-Patator": "Brute Force",
    "PortScan": "Port Scan"
}

TARGET_CLASSES = ["Normal", "DDoS", "Brute Force", "Port Scan"]

def load_data():
    csv_files = glob.glob(os.path.join(DATA_DIR, "*.csv"))
    if not csv_files:
        logger.error(f"No CSV files found in {DATA_DIR}")
        return None
    
    dfs = []
    for f in csv_files:
        logger.info(f"Loading {f}...")
        df = pd.read_csv(f)
        dfs.append(df)
    
    return pd.concat(dfs, ignore_index=True)

def preprocess(df):
    # Strip whitespace from column names
    df.columns = df.columns.str.strip()
    
    if "Label" not in df.columns:
        logger.error("Label column matching 'Label' not found.")
        return None

    # Filter and Map Labels
    df["Label"] = df["Label"].astype(str).str.strip()
    df["Class"] = df["Label"].map(LABEL_MAP)
    df = df[df["Class"].isin(TARGET_CLASSES)]

    # Drop identifiers and label
    drop_cols = ["Flow ID", "Source IP", "Source Port", "Destination IP", "Destination Port", "Protocol", "Timestamp", "Label", "Class"]
    # Keep useful features only
    X = df.drop(columns=[c for c in drop_cols if c in df.columns], errors="ignore")
    y = df["Class"]

    # Handle Inf and NaN
    X = X.replace([np.inf, -np.inf], np.nan)
    X = X.dropna()
    y = y.loc[X.index]

    return X, y

def train():
    df = load_data()
    if df is None:
        return

    logger.info("Preprocessing data...")
    X, y = preprocess(df)

    if X is None or X.empty:
        logger.error("Empty dataset after preprocessing.")
        return

    logger.info(f"Training on {len(X)} samples...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    clf = RandomForestClassifier(n_estimators=100, class_weight="balanced", n_jobs=-1, random_state=42)
    clf.fit(X_train, y_train)

    logger.info("Model trained.")
    y_pred = clf.predict(X_test)
    print(classification_report(y_test, y_pred))

    logger.info(f"Saving artifacts to {ARTIFACTS_DIR}...")
    joblib.dump(clf, MODEL_PATH)
    joblib.dump(list(X.columns), FEATURES_PATH)
    logger.success("Training complete.")

if __name__ == "__main__":
    train()
