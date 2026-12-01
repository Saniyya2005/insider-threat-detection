import numpy as np
from myapp.models import UserBehaviour

Z_THRESHOLD = 3.0   # 3 standard deviations

def zscore_detect(employee, keystroke_speed, mouse_speed):
    history = UserBehaviour.objects.filter(
        EMPLOYEE=employee
    ).order_by('-timestamp')[:50]

    if not history.exists() or history.count() < 10:
        return None, None  # Not enough data

    # Filter out zero values
    ks = np.array([float(h.keystroke_speed) for h in history if h.keystroke_speed > 0])
    ms = np.array([float(h.mouse_speed) for h in history if h.mouse_speed > 0])

    if len(ks) < 5 or len(ms) < 5:
        return None, None  # Not enough valid data

    mean_ks, std_ks = ks.mean(), ks.std() or 1
    mean_ms, std_ms = ms.mean(), ms.std() or 1

    z_ks = abs(float(keystroke_speed) - mean_ks) / std_ks
    z_ms = abs(float(mouse_speed) - mean_ms) / std_ms

    if z_ks > Z_THRESHOLD or z_ms > Z_THRESHOLD:
        return "ZScore anomaly detected", max(z_ks, z_ms)

    return None, None
