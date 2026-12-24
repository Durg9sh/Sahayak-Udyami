# Sahayak-Udyami

> AI-driven government scheme matching for marginalized entrepreneurs — describe your situation in plain language, get matched to schemes you actually qualify for.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-sahayak-udyami.vercel.app-blue?style=for-the-badge)](https://sahayak-udyami.vercel.app)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/Frontend-React-61DAFB?logo=react)](https://react.dev)

**Sahayak-Udyami** helps first-generation and marginalized entrepreneurs find the government schemes they actually qualify for. An entrepreneur describes their situation in plain language — English, Hindi, or Hinglish, typed or spoken — and the app turns it into a structured profile, checks it against a verified, versioned scheme knowledge base using a deterministic rule engine, ranks the matches by what matters most to the user, and shows financial details, the documents checklist, and where to apply.

## Live demo

The app is deployed on **Vercel**:

🔗 https://sahayak-udyami.vercel.app

- **Frontend**: static React site served from Vercel Edge
- **Backend**: FastAPI serverless function (`/api/index.py`)
- **Database**: Neon Postgres (managed), with SQLite for local development

## What the app does

| Step | What happens | Where it lives |
|---|---|---|
| **Describe your situation** | Free-text input in English / Hindi / Hinglish, plus voice input (Chrome/Edge) | `frontend/src/pages/Matcher.jsx` |
| **AI understands your profile** | LLM extracts a structured profile (category, age, income, sector, funding need…); keyword parser works offline without any API key | `backend/app/services/profile_extractor.py` |
| **Eligibility checked by rules** | Deterministic rule engine verifies each scheme — AI never guesses eligibility | `backend/app/services/eligibility.py`, `backend/app/services/engine.py` |
| **Ranked matches** | Priority-based ranking (lowest interest, highest subsidy, largest amount, no collateral, easiest process, balanced) | `backend/app/services/ranking.py` |
| **Apply with confidence** | Financial comparison, documents checklist, application steps, official source links | `frontend/src/components/SchemeCard.jsx`, `frontend/src/components/CompareTable.jsx` |
| **Explainable rejections** | "Not a match" tab shows exactly why each scheme was rejected | `why_not` reasons in the match result |
| **Verified scheme data** | Source link, last-verified date, versioning; unverified records carry a badge until an admin marks them verified | `backend/app/seed_data.py`, admin "Scheme knowledge base" page |

### Also included out of the box

- Login & registration with JWT authentication and role-based access (user / admin)
- Full admin dashboard: statistics, scheme management, user management, search activity, audit log
- Search history for logged-in users
- PostgreSQL for production (Neon on Vercel), SQLite zero-config for local dev
- REST API ready for a Flutter mobile app (not included in this repo)

## Quick start (copy-paste in VS Code)

### Prerequisites

- **Python 3.10+** — https://www.python.org/downloads (Windows: tick "Add Python to PATH")
- **Node.js 18+** — https://nodejs.org
- **VS Code** with the Python extension (optional but recommended)

### 1. Open the project

```bash
# open the folder in VS Code, or use the integrated terminal
cd sahayak-udyami
```

### 2. Start the backend (terminal 1)

```bash
cd backend
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows:
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

If PowerShell blocks the activate script on Windows, run once:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

You should see `Uvicorn running on http://127.0.0.1:8000`. API docs are at `http://localhost:8000/docs`.

### 3. Start the frontend (terminal 2)

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**.

### 4. Log in

| Role | Email | Password |
|---|---|---|
| Admin | `admin@sahayak.in` | Set via `ADMIN_PASSWORD` in `backend/.env` (first start creates the account) |
| User | Click "Create account" on the login page | Your choice (8+ chars, with uppercase, lowercase, number) |

> **Before the first start**, set a strong `ADMIN_PASSWORD` (12+ chars, uppercase, lowercase, number) and a long random `SECRET_KEY` in `backend/.env`. Never commit `.env`.

### Try a sample query

Log in as a user and paste this:

> I am a 34 year old woman from Maharashtra, SC category. I want to start a small garment manufacturing unit. My family income is 2 lakh per year and I need a loan of ₹15 lakh. I want the lowest interest.

You'll get ranked schemes with a comparison table, document checklist, application steps, and a "Not a match" tab explaining why other schemes were rejected. Try the Hindi example and the 🎤 Speak button, then log in as admin to see the dashboard fill up.

## Project structure

```
sahayak-udyami/
├── README.md
├── vercel.json                 # Vercel frontend build + API rewrite rules
├── api/index.py                # Vercel serverless entry point for the FastAPI backend
├── docker-compose.yml          # Optional: Postgres + API together
├── requirements.txt            # Python runtime dependencies
├── backend/
│   ├── .env.example            # Copy to .env (never commit .env)
│   ├── Dockerfile
│   ├── app/
│   │   ├── main.py             # FastAPI app, CORS, health check, lifespan/seed
│   │   ├── config.py           # Settings from .env
│   │   ├── database.py         # SQLAlchemy engine/session (SQLite or Postgres)
│   │   ├── models.py           # User, Scheme, SearchLog, AuditLog
│   │   ├── schemas.py          # Request/response validation (Pydantic)
│   │   ├── security.py         # PBKDF2 password hashing + JWT
│   │   ├── deps.py             # Login / admin guards
│   │   ├── seed.py             # Creates admin user + imports/starts scheme data
│   │   ├── seed_data.py        # 7 starter scheme records (Stand-Up India, MUDRA, PMEGP, NSFDC, NSTFDC, NBCFDC, PM Vishwakarma)
│   │   ├── routers/            # auth.py, match.py, admin.py
│   │   ├── services/           # profile_extractor, eligibility, ranking, retrieval, engine
│   │   └── tests/              # pytest suite
│   └── requirements-dev.txt
└── frontend/
    ├── .env.example            # VITE_API_URL for production
    ├── Dockerfile
    ├── nginx.conf
    ├── index.html
    ├── package.json
    ├── vite.config.js          # Dev proxy to http://localhost:8000
    ├── public/favicon.svg
    └── src/
        ├── main.jsx, App.jsx, api.js, auth.jsx, styles.css, theme.jsx
        ├── components/         # UserLayout, SchemeCard, CompareTable, BarList
        └── pages/              # Login, Matcher, MatchPreferences, Results, SchemeDetail, History, admin/*
```

## Configuration

Copy `backend/.env.example` to `backend/.env` and edit:

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | `sqlite:///./sahayak.db` for local dev; Neon Postgres URL for production |
| `SECRET_KEY` | Long random string (`python -c "import secrets; print(secrets.token_hex(32))"`) |
| `ADMIN_PASSWORD` | First admin account, 12+ chars with uppercase/lowercase/number |
| `ANTHROPIC_API_KEY` | Optional — enables LLM profile understanding (English/Hindi/Hinglish) |
| `LLM_MODEL` | Model used when the API key is set |
| `CORS_ORIGINS` | Comma-separated frontend URLs allowed to call the API |
| `ENVIRONMENT` | `development` or `production` (production enforces strong secrets) |

In production, set `VITE_API_URL` in `frontend/.env.example` to your API address and add the frontend's address to `CORS_ORIGINS` in the backend settings.

## Run the tests

```bash
cd backend
pip install -r requirements-dev.txt   # runtime deps + pytest
python -m pytest -q
```

The suite covers API smoke flows, the rule engine, ranking, text parsing (English and Hindi), configuration, and password/token handling. CI runs the same suite on every push.

## Deployment (Vercel + Neon)

This project is deployed on **Vercel** at https://sahayak-udyami.vercel.app.

### Frontend (Vercel static)

`vercel.json` builds the frontend with `npm install && npm run build` and serves `frontend/dist`. Client-side routes fall back to `index.html`.

### Backend (Vercel serverless function)

`api/index.py` adds `backend/` to the Python path and imports the FastAPI `app`. It prefers Neon Postgres environment variables (`DATABASE_URL`, `POSTGRES_URL`, `DATABASE_URL_UNPOOLED`) and requires `DATABASE_URL` when running on Vercel.

### Steps

1. Import this repo into Vercel.
2. Add environment variables in the Vercel project settings: `DATABASE_URL` (Neon Postgres), `SECRET_KEY`, `ADMIN_PASSWORD`, `ANTHROPIC_API_KEY` (optional), `CORS_ORIGINS` (your frontend URL), `ENVIRONMENT=production`.
3. Connect a Neon Postgres database to the Vercel project.
4. Deploy. The first backend start creates the admin account and seeds the starter schemes.

### Alternative: Docker

```bash
docker compose up --build   # PostgreSQL + API
cd frontend && npm run dev  # frontend as usual
```

Or deploy `backend/` and `frontend/` as separate containers; each Dockerfile is self-contained.

## Admin dashboard guide

- **Dashboard**: users, searches, searches with no match, scheme verification health, searches per day, most recommended schemes, category/business-type breakdowns.
- **Scheme knowledge base**: add, edit, hide, delete schemes. Every edit creates a new version and resets the record to "unverified" until you click **Mark verified**.
- **Eligibility rules** are JSON with built-in help in the editor, e.g. `{"field": "age", "op": "gte", "value": 18, "label": "Age 18 or above"}`.
- **Users**: change roles, disable or enable accounts.
- **Activity & audit**: what users searched for, and a log of every admin change.

### Verified scheme data (important)

The 7 starter schemes in `backend/app/seed_data.py` are **indicative prototype data** (Stand-Up India, MUDRA, PMEGP, NSFDC, NSTFDC, NBCFDC, PM Vishwakarma). Limits, income caps, interest and subsidy details change, and some are shown as "set by lender" on purpose. They are stored **unverified** and the app shows an "unverified" badge.

Before a demo or real use: open each scheme's official page, correct the record in the admin dashboard (Admin > Scheme knowledge base > Edit), then click **Mark verified**.

## Ideas for next steps

- Flutter mobile app on the same REST API
- Embeddings-based retrieval (pgvector) replacing TF-IDF
- More schemes and states
- Full Hindi and regional-language UI
- SMS/WhatsApp delivery of the documents checklist

## Troubleshooting

| Problem | Fix |
|---|---|
| "Cannot reach the server" on login | Backend isn't running — start terminal 1 (Step 2) |
| `ModuleNotFoundError` starting the backend | The virtualenv isn't active — re-run the activate command, then `pip install -r requirements.txt` |
| Port 8000 already in use | Run on another port (`--port 8001`) and change the proxy target in `frontend/vite.config.js` |
| Admin login says incorrect password | The admin is created once from `.env` at first start — delete `backend/sahayak.db` and restart to recreate |
| Speak button missing | Your browser has no speech recognition — use Chrome or Edge |

---

## License

MIT — see [LICENSE](LICENSE).

Deployed on Vercel.
