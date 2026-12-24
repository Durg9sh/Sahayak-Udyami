# Sahayak-Udyami: AI-Driven Scheme Matching for Marginalized Entrepreneurs

Team NEXORA, Smart India Hackathon 2026, Problem Statement 26092.

An entrepreneur describes their situation in plain language. AI turns it into a structured profile, a
rule engine checks it against scheme eligibility rules, suitable schemes are ranked by what matters to the
user, and the app shows financial details, the documents checklist and where to apply.

## 1. How the app follows your PPT

| PPT idea | Where it is in the code |
|---|---|
| Natural-language input (English / Hindi / Hinglish, plus voice) | `frontend/src/pages/Matcher.jsx` |
| AI profile understanding (LLM + NLP) | `backend/app/services/profile_extractor.py` (LLM if you set an API key, keyword parser otherwise) |
| Verified scheme knowledge base, with source link, last-verified date and version | `backend/app/seed_data.py`, `models.py`, admin "Scheme knowledge base" page |
| Retrieval over scheme data (RAG) | `backend/app/services/retrieval.py` (TF-IDF now, same interface can be swapped for embeddings) |
| Eligibility verification by deterministic rules | `backend/app/services/eligibility.py` |
| "Ask, don't guess" for missing information | `missing_fields` in the match result, "A few quick questions" form |
| "Show why it does not match" | "Not a match" tab, `why_not` reasons |
| Priority-based ranking | `backend/app/services/ranking.py` |
| Financial comparison, documents checklist, application route | `SchemeCard.jsx`, `CompareTable.jsx` |
| React.js frontend, FastAPI backend, PostgreSQL | Yes. SQLite is the default for easy local running; PostgreSQL is one setting away (section 7) |
| Cloud deployment | `backend/Dockerfile`, `docker-compose.yml` (section 9) |
| Flutter mobile app | **Not included.** The REST API is ready for it. |

Added on top of the PPT: login and registration, JWT auth, role-based access, the full admin dashboard
(statistics, scheme management, user management, search activity, audit log).

## 2. Important: the scheme data must be verified by you

The 7 starter schemes in `backend/app/seed_data.py` are **indicative data written for the prototype**
(Stand-Up India, MUDRA, PMEGP, NSFDC, NSTFDC, NBCFDC, PM Vishwakarma). Limits, income caps,
interest and subsidy details change and some are shown as "set by lender" on purpose. They are stored as
**unverified**, and the app shows an "unverified" badge to users.

Before a demo or real use: open each scheme's official page, correct the record in the admin dashboard
(Admin > Scheme knowledge base > Edit), then click **Mark verified**. That is the "verified and versioned data"
strategy from your PPT.

## 3. Folder structure

```
sahayak-udyami/
├── README.md
├── docker-compose.yml          (optional: PostgreSQL + API)
├── backend/
│   ├── requirements.txt
│   ├── .env.example            (copy to .env)
│   ├── Dockerfile
│   ├── app/
│   │   ├── main.py             FastAPI app, startup, CORS
│   │   ├── config.py           settings from .env
│   │   ├── database.py         SQLAlchemy engine/session
│   │   ├── models.py           User, Scheme, SearchLog, AuditLog
│   │   ├── schemas.py          request/response validation
│   │   ├── security.py         password hashing + JWT
│   │   ├── deps.py             login / admin guards
│   │   ├── seed.py             creates admin user + starter schemes
│   │   ├── seed_data.py        the starter scheme records
│   │   ├── routers/            auth.py, match.py, admin.py
│   │   └── services/           profile_extractor, eligibility, ranking, retrieval, engine
│   └── tests/test_services.py
└── frontend/
    ├── package.json, vite.config.js, index.html
    └── src/
        ├── main.jsx, App.jsx, api.js, auth.jsx, styles.css
        ├── components/         UserLayout, SchemeCard, CompareTable, BarList
        └── pages/              Login, Matcher, History, admin/*
```

## 4. Copy-paste setup in VS Code

### Prerequisites (install once)

- **Python 3.10 or newer**: https://www.python.org/downloads/ (on Windows tick "Add Python to PATH")
- **Node.js 18 or newer**: https://nodejs.org
- **VS Code** with the "Python" extension

### Step 1: open the project

Unzip `sahayak-udyami.zip`, then in VS Code: **File > Open Folder > sahayak-udyami**.
Open the built-in terminal with **Ctrl + `** (backtick).

### Step 2: start the backend (terminal 1)

**Windows (PowerShell):**

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

If PowerShell blocks the activate script, run this once and try again:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

**macOS / Linux:**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

You should see `Uvicorn running on http://127.0.0.1:8000`. The first start creates the database
(`sahayak.db`), the admin account and the starter schemes. API docs: http://localhost:8000/docs

### Step 3: start the frontend (terminal 2, click the **+** in the terminal panel)

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**.

### Step 4: log in

| Role | Email | Password |
|---|---|---|
| Admin | `admin@sahayak.in` | `Admin@12345` |
| User | click "Create account" on the login page | your choice (8+ characters) |

Set a unique admin password in `backend/.env` (`ADMIN_PASSWORD`) **before the first start**. It must be at least
12 characters and include uppercase and lowercase letters and a number. Also replace
`SECRET_KEY` with a long random string (the server logs a warning when the default or a weak key is in use).
The admin account is only created once, so to change it later, delete `backend/sahayak.db` and restart
(this erases all data).

> **Never commit `backend/.env`** — it is already ignored by git. Never put real credentials (database URLs, API keys)
> into `backend/.env.example` either; it is a template. If a real credential was ever committed or shared in chat,
> rotate it immediately.

## 5. Try it

Log in as a user and paste this:

> I am a 34 year old woman from Maharashtra, SC category. I want to start a small garment manufacturing unit.
> My family income is 2 lakh per year and I need a loan of ₹15 lakh. I want the lowest interest.

You get ranked schemes with a comparison table, document checklist and application steps, plus the "Not a match"
tab explaining why other schemes were rejected. Try the Hindi example and the 🎤 Speak button (works in Chrome
and Edge). Then log in as admin to see the dashboard fill up.

## 6. Run the tests

```bash
cd backend
pip install -r requirements-dev.txt   # runtime deps + pytest
python -m pytest -q
```

The backend test suite covers API smoke flows, the rule engine, ranking, text parsing (English and Hindi),
configuration and password/token handling.

## 7. Switch to PostgreSQL (as in the PPT)

1. Install PostgreSQL (or run `docker compose up db`, see section 9).
2. In `backend/.env` set:
   `DATABASE_URL=postgresql://sahayak:sahayak@localhost:5432/sahayak`
3. Restart the backend. Tables are created automatically.

When the configured database already contains the scheme catalog tables (`schemes`, `scheme_rules`,
`scheme_sources`, `scheme_documents`), startup imports its schemes into separate `sahayak_*` application
tables. The existing catalog and user tables are left untouched. Source rules, available documents,
official URLs and verification dates are mapped into the app's format; unsupported rule formats stop
the import instead of being silently dropped.

## 8. Turn on the AI language model (optional)

Without a key, the app uses a built-in keyword parser. It works, but an LLM understands much more varied
wording and Hindi/Hinglish. To enable it, put your key in `backend/.env`:

```
ANTHROPIC_API_KEY=your-key-here
```

Restart the backend. The result page then says "Understood by AI language model". The LLM only extracts facts from
the user's text. **Eligibility is always decided by the rule engine**, and values the user did not state stay empty
so the app asks instead of guessing. If the API call fails, the app falls back to the keyword parser.

## 9. Docker and deployment

```bash
docker compose up --build        # PostgreSQL + API on port 8000
cd frontend && npm run dev       # frontend as usual
```

For the cloud: deploy `backend/` as a container (it reads all settings from environment variables), use a managed
PostgreSQL, and build the frontend with `npm run build` (output in `frontend/dist`), hosting it on any static host.
Set `VITE_API_URL` to your API address when building, and add the frontend's address to `CORS_ORIGINS` in the
backend settings. In production, always set a strong `SECRET_KEY` and `ADMIN_PASSWORD`.

## 10. Admin dashboard guide

- **Dashboard**: users, searches, searches with no match, scheme verification health, searches per day, most
  recommended schemes, category and business-type breakdowns.
- **Scheme knowledge base**: add, edit, hide, delete schemes. Every edit creates a new version and resets the
  record to "unverified" until you click **Mark verified**.
- **Eligibility rules** are JSON, with built-in help in the editor. An example rule:
  `{"field": "age", "op": "gte", "value": 18, "label": "Age 18 or above"}`
- **Users**: change roles, disable or enable accounts.
- **Activity and audit**: what users searched for, and a log of every admin change.

## 11. Troubleshooting

| Problem | Fix |
|---|---|
| `Cannot reach the server` on the login page | Backend is not running. Start terminal 1 (Step 2). |
| `ModuleNotFoundError` when starting the backend | The virtual environment is not active. Re-run the activate command, then `pip install -r requirements.txt`. |
| Port 8000 already in use | Run `uvicorn app.main:app --reload --port 8001` and change the proxy target in `frontend/vite.config.js`. |
| Login says incorrect password for admin | The admin is created once with the password from `.env` at first start. Delete `backend/sahayak.db` and restart to recreate. |
| The Speak button is missing | Your browser has no speech recognition. Use Chrome or Edge. |

## 12. Ideas for next steps

Flutter mobile app on the same API, embeddings-based retrieval (pgvector) replacing TF-IDF, more schemes and states,
full Hindi and regional-language user interface, SMS or WhatsApp delivery of the checklist.
