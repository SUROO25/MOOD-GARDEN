# 🌱 Mood Garden — AI-Powered Student Wellness Companion

A secure student wellness platform combining behavioral check-ins, a rule-based
wellness/stress scoring engine, an AI wellness chat assistant, a 60-day guided
program, and a consent-gated psychologist portal.

This is a **working MVP** built to match the product spec: real authentication
(JWT), a real database (SQLite via SQLAlchemy), a real (rule-based, explainable)
scoring engine standing in for a trained ML model, and a full set of frontend
pages. It is not a diagnostic tool — it never claims to diagnose any condition.

---

## ✨ Features implemented

- **Auth**: register, login, logout, JWT access + refresh tokens (auto-logout
  after 30 min inactivity), forgot/reset password
- **Check-ins**: emoji tap, free-text, and voice (via the browser's built-in
  Web Speech API, transcribed client-side, then scored server-side)
- **Wellness engine** (`app/ml/wellness_engine.py`): converts mood + sleep +
  screen time + activity into a stress level, wellness score, and category,
  with a documented, tunable weighting scheme
- **Personalized recommendations**: rule-based mapping from weak sub-scores to
  suggestion categories (sleep hygiene, digital detox, movement, stress
  management, etc.)
- **Dashboard**: stress %, wellness score, mood trend, sub-scores, and a
  Chart.js trend graph — plus a signature "growth meter" visual (wellness
  rendered as a growing garden stem)
- **AI Wellness Assistant**: keyword-based supportive chat with crisis-language
  detection that surfaces real crisis resources (988 in the US)
- **60-day wellness program**: 4 phases (Awareness → Healthy Routine → Stress
  Management → Lifestyle Optimization), with daily activity completion
  tracking
- **Activities & Nutrition pages**: general wellness activity library and
  non-medical nutrition guidance
- **Progress page**: completion stats and history
- **Profile**: edit details, change password, delete account, and a **consent
  toggle** that controls whether a psychologist can see your reports
- **Psychologist portal**: separate login/registration, dashboard listing only
  students who've explicitly opted in, per-student report with chart + recent
  check-ins

## 🧱 Tech stack

- Backend: Python, Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS
- Database: SQLite (swap `DATABASE_URL` for MySQL/Postgres in production)
- Frontend: HTML5, CSS3 (custom design system, no framework), vanilla JS
- Charts: Chart.js (via CDN)

## 📁 Project structure

```
mood-garden/
├── app/
│   ├── auth/            # register, login, refresh, logout, password reset
│   ├── checkin/         # emoji / text / voice check-ins
│   ├── dashboard/       # summary + chart data
│   ├── chat/            # AI wellness assistant
│   ├── activities/      # 60-day program + activity library
│   ├── profile/         # profile, consent, password, delete account
│   ├── psychologist/    # consent-gated student reports
│   ├── ml/               wellness_engine.py — scoring + recommendations
│   └── utils/             ai_responses.py — rule-based chat engine
├── static/
│   ├── css/style.css     # design system (moss/sage/honey "garden" theme)
│   └── js/                api.js, nav.js
├── templates/            # all HTML pages
├── config.py / extensions.py / models.py / run.py
├── seed_demo_data.py     # optional: creates a demo student + psychologist
├── requirements.txt
└── .env.example
```

## 🚀 Running locally

```bash
cd mood-garden
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # then edit SECRET_KEY / JWT_SECRET_KEY
python run.py
```

The app serves both the API and the frontend at **http://localhost:5000**.

Optional — seed some demo data so the dashboard isn't empty on first look:

```bash
python seed_demo_data.py
```

This creates:
- Student: `demo.student@example.com` / `password123` (consent already enabled)
- Psychologist: `demo.counselor@example.com` / `password123`

## ⚠️ Known limitations of this MVP (documented on purpose)

- **Wellness scoring** is a transparent, weighted rule-based model, not a
  trained ML model — there's no labeled dataset to train on yet. The scoring
  function is isolated in one file (`wellness_engine.py`) specifically so it
  can later be swapped for a real `scikit-learn` model trained on real
  outcomes, without touching any route code.
- **AI chat** is keyword/intent-based, not an LLM. `generate_reply()` in
  `ai_responses.py` is a clean seam for later plugging in a real LLM API call.
- **Email/OTP delivery** isn't wired to a real provider. `forgot-password`
  currently returns the reset token directly in the API response for local
  testing — plug in an email service (SendGrid, SES, etc.) before production
  and remove `dev_reset_token` from the response.
- **Voice check-in** transcribes speech client-side using the browser's Web
  Speech API (Chrome/Edge support it; Firefox/Safari support varies) — no
  audio is uploaded to the server, only the resulting text.
- Logged-out JWTs are tracked in an in-memory set — fine for a single dev
  process, but swap for Redis before running multiple workers in production.
- This was built and syntax-checked in a sandboxed environment without
  internet access, so dependencies could not be `pip install`-ed and the
  server could not be run end-to-end before handing it to you. **Please run
  it locally first** (steps above) and let me know if anything breaks — happy
  to fix it fast.

## 📤 Pushing to GitHub

This folder is already a git repository with an initial commit. To push it to
your own GitHub repo:

```bash
cd mood-garden

# 1. Create a new empty repo on GitHub first (no README/license — this repo already has one), then:
git remote add origin https://github.com/<your-username>/<your-repo-name>.git

# 2. Push
git branch -M main
git push -u origin main
```

If you'd rather use SSH:
```bash
git remote add origin git@github.com:<your-username>/<your-repo-name>.git
git push -u origin main
```

## 🔒 Security notes for production

- Set strong, unique `SECRET_KEY` and `JWT_SECRET_KEY` values (never commit
  real secrets — `.env` is already gitignored)
- Serve behind HTTPS/TLS
- Move from SQLite to a managed Postgres/MySQL instance
- Replace the in-memory JWT blocklist with Redis
- Add rate limiting on `/api/auth/*` endpoints
- Wire up a real transactional email provider for verification/reset emails
