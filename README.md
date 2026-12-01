# Insider Threat Detection: a Django prototype

A prototype web app that flags unusual employee behaviour. It combines face verification at login, a working-hours rule, and anomaly checks on keystroke speed and mouse speed. It is a college project (BCA, 2026). The behaviour data was **synthetic (AI-generated)**, and the system has not been validated on real people's behaviour.

**How this was built:** This prototype is a college project from Christ College (Autonomous), Irinjalakuda. It uses an Isolation Forest and face verification, and all behaviour data in it is synthetic.

## What it does

Login is username and password, then a webcam photo. Face verification detects the face (MTCNN), turns it into an embedding (InceptionResnetV1, pretrained on VGGFace2, via `facenet-pytorch`) and compares it with the employee's saved embedding by Euclidean distance. It matches if the distance is below 0.90. A login outside working hours raises a time-anomaly alert, and a late login raises a late-login alert. A similar logout verification page exists (not reviewed for this README).

Behaviour readings go through these checks (`myapp/utils/anomaly_engine.py`):

| # | Check | Rule |
|---|---|---|
| 1 | Sudden spike | typing or mouse speed more than double the previous reading (and above 60 / 70) |
| 2 | Absolute limits | typing above 100 or mouse above 120 (possible bot); typing below 3 or mouse below 5 (very low activity) |
| 3 | Isolation Forest | scikit-learn model scores the average of the last 8 readings (needs at least 3) |
| 4 | Z-score | a value more than 4 standard deviations from the last 8 readings (needs at least 8) |

A spike, or a value above the high limit, raises one alert and stops the remaining checks for that reading.

## Tech

Python, Django, MySQL, NumPy, scikit-learn, PyTorch, facenet-pytorch, Pillow.

## Setup (not tested from a clean clone)

Not included: face images, saved embeddings (`.npy`), trained models (`.pkl`), uploads and a requirements file. Without them, face verification and the ML check cannot run. Secrets come from environment variables:

    $env:DJANGO_SECRET_KEY = "any-long-random-string"
    $env:DB_USER = "your-mysql-user"
    $env:DB_PASSWORD = "your-mysql-password"
    python manage.py migrate
    python manage.py runserver

## Known limitations

- Synthetic behaviour data only, so real-world detection quality is unknown.
- Only two signals (keystroke and mouse speed). This is not full keystroke-dynamics biometrics.
- Thresholds are fixed constants in the code.
- The behaviour model is saved to a single shared file, so training for one employee overwrites another's. It is not truly per-employee.
- The login view has no liveness check, so spoofing with a photo has not been ruled out. The 0.90 match threshold is not evaluated for false accepts or rejects in this repository.
- Not production-ready: `DEBUG = True`, empty `ALLOWED_HOSTS`.
- Several views, including employee creation, use `@csrf_exempt`, which disables CSRF protection.
- Not yet checked: whether employee creation is restricted to admins (it is `@login_required`).
- Unused or experimental files: `rec1.py`, `tr1.py`, `myapp/ml_model.py` (demo model on random data), `zscore_detector.py`, `rules_detector.py`.
- No automated tests and no requirements file.
- Face and behaviour monitoring is privacy-sensitive. A real deployment would need consent, retention rules and data protection. No real people's images are included here.
