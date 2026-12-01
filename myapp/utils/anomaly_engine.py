import numpy as np
from .ml_model import predict_anomaly
from myapp.models import UserBehaviour, Alert

# Absolute thresholds for very low/high activity
MAX_KEYSTROKE_SPEED = 100   # fast typing
MAX_MOUSE_SPEED = 120       # fast mouse
MIN_KEYSTROKE_SPEED = 3     # very slow typing
MIN_MOUSE_SPEED = 5         # very slow mouse

ROLLING_WINDOW = 8          # last 8 records for ML averaging
Z_THRESHOLD = 4.0           # optional Z-score detection


def run_full_anomaly_analysis(employee, keystroke_speed, mouse_speed, active_window):
    """
    Detect anomalies in user behavior combining:
    1. Sudden spike detection
    2. Absolute thresholds
    3. ML anomaly detection
    4. Z-score detection
    """
    recent = list(UserBehaviour.objects.filter(
        EMPLOYEE=employee
    ).order_by('-timestamp')[:ROLLING_WINDOW])

    # -------------------------
    # 1. Sudden spike detection
    # -------------------------
    if len(recent) >= 1:
        prev = recent[0]
        if keystroke_speed > prev.keystroke_speed * 2 and keystroke_speed > 60:
            Alert.objects.create(
                USERBEHAVIOUR=prev,
                message="Sudden spike in typing speed – anomaly detected",
                score=f"{prev.keystroke_speed} → {keystroke_speed}"
            )
            return

        if mouse_speed > prev.mouse_speed * 2 and mouse_speed > 70:
            Alert.objects.create(
                USERBEHAVIOUR=prev,
                message="Sudden spike in mouse speed – anomaly detected",
                score=f"{prev.mouse_speed} → {mouse_speed}"
            )
            return

    # -------------------------
    # 2. Absolute thresholds
    # -------------------------
    if keystroke_speed > MAX_KEYSTROKE_SPEED:
        Alert.objects.create(
            USERBEHAVIOUR=recent[0] if recent else None,
            message="Fast typing - possible bot",
            score=str(keystroke_speed)
        )
        return

    if mouse_speed > MAX_MOUSE_SPEED:
        Alert.objects.create(
            USERBEHAVIOUR=recent[0] if recent else None,
            message="Fast mouse movement - possible bot",
            score=str(mouse_speed)
        )
        return

    if keystroke_speed < MIN_KEYSTROKE_SPEED:
        Alert.objects.create(
            USERBEHAVIOUR=recent[0] if recent else None,
            message="Very low typing activity",
            score=str(keystroke_speed)
        )

    if mouse_speed < MIN_MOUSE_SPEED:
        Alert.objects.create(
            USERBEHAVIOUR=recent[0] if recent else None,
            message="Very low mouse activity",
            score=str(mouse_speed)
        )

    # -------------------------
    # 3. ML anomaly detection on rolling average
    # -------------------------
    if len(recent) >= 3:
        ks_vals = [b.keystroke_speed for b in recent]
        ms_vals = [b.mouse_speed for b in recent if b.mouse_speed > 0]

        avg_ks = np.mean(ks_vals)
        avg_ms = np.mean(ms_vals) if ms_vals else 10

        ml_result, score = predict_anomaly(avg_ks, avg_ms)
        if ml_result == -1:
            Alert.objects.create(
                USERBEHAVIOUR=recent[0],
                message="ML anomaly detected",
                score=round(float(score), 2)
            )

    # -------------------------
    # 4. Z-score detection (optional)
    # -------------------------
    if len(recent) >= 8:
        ks_arr = np.array([b.keystroke_speed for b in recent])
        ms_arr = np.array([b.mouse_speed for b in recent])

        mean_ks, std_ks = ks_arr.mean(), ks_arr.std() or 1
        mean_ms, std_ms = ms_arr.mean(), ms_arr.std() or 1

        z_ks = abs(keystroke_speed - mean_ks) / std_ks
        z_ms = abs(mouse_speed - mean_ms) / std_ms

        if z_ks > Z_THRESHOLD or z_ms > Z_THRESHOLD:
            Alert.objects.create(
                USERBEHAVIOUR=recent[0],
                message="Z-score anomaly detected",
                score=max(z_ks, z_ms)
            )
