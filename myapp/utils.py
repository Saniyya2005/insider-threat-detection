# detection/utils.py

import numpy as np
from .models import UserBehaviour, Alert

Z_THRESHOLD = 3.0  # alert only if 3 std deviations away

def check_user_activity(user, keystroke_speed, mouse_speed):
    # fetch last 50 records as baseline
    history = UserBehaviour.objects.filter(user=user).order_by('-timestamp')[:50]
    if not history.exists():
        # first few records, just store
        return

    ks = np.array([h.keystroke_speed for h in history])
    ms = np.array([h.mouse_speed for h in history])

    # compute mean & std
    mean_ks, std_ks = ks.mean(), ks.std() or 1
    mean_ms, std_ms = ms.mean(), ms.std() or 1

    # compute z-scores
    z_ks = abs(keystroke_speed - mean_ks) / std_ks
    z_ms = abs(mouse_speed - mean_ms) / std_ms

    if z_ks > Z_THRESHOLD or z_ms > Z_THRESHOLD:
        Alert.objects.create(
            user=user,
            message="Abnormal behavior detected!",
            score=max(z_ks, z_ms)
        )
