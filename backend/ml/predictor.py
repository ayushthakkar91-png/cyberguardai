import os
import joblib
import pandas as pd
import numpy as np
from loguru import logger

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACTS_DIR = os.path.join(BASE_DIR, "ml", "artifacts")
MODEL_PATH = os.path.join(ARTIFACTS_DIR, "rf_model.joblib")
FEATURES_PATH = os.path.join(ARTIFACTS_DIR, "feature_columns.joblib")

class Predictor:
    def __init__(self):
        self.model = None
        self.features = None
        self.load_artifacts()

    def load_artifacts(self):
        if os.path.exists(MODEL_PATH) and os.path.exists(FEATURES_PATH):
            try:
                self.model = joblib.load(MODEL_PATH)
                self.features = joblib.load(FEATURES_PATH)
                logger.info("Model and features loaded successfully.")
            except Exception as e:
                logger.error(f"Failed to load artifacts: {e}")
        else:
            logger.warning("Model artifacts not found. Predictions will fail until model is trained.")

    def predict(self, input_data: dict | list):
        if not self.model or not self.features:
            raise ValueError("Model not loaded.")

        # Convert input to DataFrame aligned with feature columns
        if isinstance(input_data, list):
             # Assuming list is in correct order of features
             if len(input_data) != len(self.features):
                 raise ValueError(f"Expected {len(self.features)} features, got {len(input_data)}")
             df = pd.DataFrame([input_data], columns=self.features)
        elif isinstance(input_data, dict):
            df = pd.DataFrame([input_data])
            # Ensure all expected columns exist, fill missing with 0
            for col in self.features:
                if col not in df.columns:
                    df[col] = 0
            df = df[self.features] # Reorder

        # Predict
        prediction = self.model.predict(df)[0]
        probs = self.model.predict_proba(df)[0]
        confidence = np.max(probs)

        # Determine Severity
        severity = "Low"
        if prediction != "Normal":
            if confidence > 0.8:
                severity = "Critical"
            elif confidence > 0.5:
                severity = "High"
            else:
                severity = "Medium"

        return prediction, float(confidence), severity

predictor = Predictor()
