def rule_based_detection(keystroke_speed, mouse_speed, active_window):
    alerts = []

    # 1 - Dangerous apps
    dangerous_words = [
        "cmd", "powershell", "taskmgr", "regedit",
        "processhacker", "anydesk", "teamviewer", "remote"
    ]

    for word in dangerous_words:
        if word in active_window.lower():
            alerts.append(("Dangerous application opened: " + active_window, "95"))

    # 2 - Unusual typing behavior
    if keystroke_speed > 200:
        alerts.append(("Fast typing - possible bot", "80"))

    if keystroke_speed < 5:
        alerts.append(("Very low typing activity", "20"))

    # 3 - Unusual mouse patterns
    if mouse_speed > 2500:
        alerts.append(("Suspicious fast mouse movement", "70"))

    if mouse_speed < 10:
        alerts.append(("Very low mouse activity", "10"))

    return alerts
