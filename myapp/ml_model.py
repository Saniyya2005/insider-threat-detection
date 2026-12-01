import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
import os

MODEL_FILE = "model.pkl"

def train_demo_model():
    """Train a simple demo model (normal random data)"""
    data = np.random.normal(size=(200, 2))
    model = IsolationForest(contamination=0.05, random_state=42)
    model.fit(data)
    joblib.dump(model, MODEL_FILE)
    print("Model trained & saved")

def load_model():
    if not os.path.exists(MODEL_FILE):
        train_demo_model()
    return joblib.load(MODEL_FILE)

def predict_anomaly(keystroke_speed, mouse_speed):
    model = load_model()
    data = np.array([[keystroke_speed, mouse_speed]])
    result = model.predict(data)[0]   # -1 = anomaly, 1 = normal
    score = model.score_samples(data)[0]
    return result, score
