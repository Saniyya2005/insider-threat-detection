import numpy as np
import joblib
import os
from myapp.models import UserBehaviour
from sklearn.ensemble import IsolationForest

# ------------------------
# Save the model in a separate folder
# ------------------------
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_FOLDER = os.path.join(PROJECT_ROOT, "ml_models")
os.makedirs(MODEL_FOLDER, exist_ok=True)
MODEL_FILE = os.path.join(MODEL_FOLDER, "user_behavior_model.pkl")


def train_model_for_employee(employee_id):
    """
    Train Isolation Forest on user's normal behavior.
    Only call this after collecting a few minutes of normal activity.
    """
    records = UserBehaviour.objects.filter(EMPLOYEE_id=employee_id).order_by('timestamp')
    if not records.exists():
        print("⚠ No records to train model")
        return

    # Convert to float and skip invalid values
    data = []
    for r in records:
        try:
            ks = float(r.keystroke_speed)
            ms = float(r.mouse_speed)
            if ks > 0 or ms > 0:  # ignore idle records
                data.append([ks, ms])
        except (ValueError, TypeError):
            continue

    data = np.array(data)
    if len(data) < 5:
        print("⚠ Not enough valid data to train model")
        return

    model = IsolationForest(contamination=0.08, n_estimators=200, random_state=42)
    model.fit(data)

    joblib.dump(model, MODEL_FILE)
    print(f"✔ Model trained and saved at {MODEL_FILE} for employee {employee_id}")


def load_model():
    if not os.path.exists(MODEL_FILE):
        print("⚠ Model not trained yet")
        return None
    return joblib.load(MODEL_FILE)


def predict_anomaly(keystroke_speed, mouse_speed):
    """ 
    Predict if current activity is anomalous (-1) or normal (1)
    """
    model = load_model()
    if model is None:
        return 1, 0  # treat as normal if model not trained

    try:
        ks = float(keystroke_speed)
        ms = float(mouse_speed)
    except (ValueError, TypeError):
        ks = 0
        ms = 0

    data = np.array([[ks, ms]])
    result = model.predict(data)[0]    # -1 = anomaly, 1 = normal
    score = model.score_samples(data)[0]
    return result, score
