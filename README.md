# Healthcare BI & Analytics Platform

A portfolio-grade, full-stack healthcare analytics application that ingests synthetic
healthcare data, exposes a reporting/analytics API, ships a dashboard UI, and includes
a readmission-risk predictive model.

> Synthetic/mock data only. Not a clinical tool. Not Epic-affiliated. HIPAA-style
> safeguards are implemented for demonstration; the project makes no claim of HIPAA
> compliance.

## Features

- Executive, Clinical Outcomes, Revenue Cycle, and Data Extract dashboards
- Reporting KPIs: patient volume, average length of stay, readmission rate, payer mix,
  denial rate, billed revenue, collection rate
- Filterable by date range, department, payer, diagnosis, provider
- CSV data extracts with PII-style masking for low-privilege roles
- 30-day readmission risk model (`scikit-learn` random forest) with API-exposed inference
- Role-based access control (admin, analyst, clinician, finance, viewer)
- Immutable audit log of logins, exports, and predictions
- Auto-generated OpenAPI/Swagger docs
- Unit + integration + validation + ML tests with `pytest`
- Docker / docker-compose for one-command local startup

## Architecture

```
Browser ──► Next.js 14 (App Router, Tailwind, Recharts, SWR)
                  │  JWT in Authorization header
                  ▼
           FastAPI (Pydantic v2, SQLAlchemy 2.0)
                  │
     ┌────────────┼────────────────┐
     ▼            ▼                ▼
 PostgreSQL  Audit Log    scikit-learn model
   (OLTP +     table        (joblib artifact)
   reporting)
```

## Tech Stack

- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2, Pydantic v2, Uvicorn
- **Database:** PostgreSQL 16 (SQLite for tests)
- **ML:** scikit-learn, pandas, joblib
- **Frontend:** Next.js 14 (App Router), React 18, TypeScript, Tailwind, Recharts, SWR
- **Auth:** JWT (python-jose) + bcrypt (passlib)
- **Testing:** pytest, httpx, FastAPI TestClient
- **Ops:** Docker, docker-compose

## Project Layout

```
backend/
  app/
    api/v1/           REST routers (auth, analytics, reports, extracts, predict, health)
    core/             config, security, roles (RBAC)
    db/               SQLAlchemy engine + metadata bootstrap
    models/           ORM: patients, providers, encounters, diagnoses, procedures, claims, outcomes, users, audit
    schemas/          Pydantic request/response models
    services/         analytics SQL + audit writer
    ml/               synthetic data, training, inference
    seed/             deterministic data generator
  tests/              pytest (auth, analytics service, API integration, ML)
frontend/
  src/app/            Next.js App Router pages (login + 4 dashboards)
  src/components/     Shell, KpiCard, Filters
  src/lib/api.ts      typed fetch wrapper with session + JWT handling
docs/                 architecture, schema, API, agile artifacts
docker-compose.yml    db + backend + frontend stack
```

## Quick Start (Docker)

```bash
git clone <your-fork>
cd "Healthcare BI & Analytics Platform"
docker compose up --build
```

On first boot the backend container will:

1. Create the schema (`python -m app.db.init_db`)
2. Seed ~2,000 patients / ~8,000 encounters (`python -m app.seed.seed`)
3. Train the readmission model (`python -m app.ml.train`)
4. Launch Uvicorn on port 8000

Then open:

- UI: http://localhost:3000
- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health/ready

## Quick Start (Local, no Docker)

```bash
# Terminal 1 - Postgres (or use docker run)
docker run --name hbi-pg -e POSTGRES_USER=hbi -e POSTGRES_PASSWORD=hbi -e POSTGRES_DB=hbi -p 5432:5432 -d postgres:16-alpine

# Terminal 2 - Backend
cd backend
python -m venv .venv && . .venv/Scripts/activate   # or source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m app.db.init_db
python -m app.seed.seed
python -m app.ml.train
uvicorn app.main:app --reload --port 8000

# Terminal 3 - Frontend
cd frontend
npm install
npm run dev
```

## Demo Users

| Email                 | Password        | Role      |
| --------------------- | --------------- | --------- |
| admin@hbi.local       | ChangeMe123!    | admin     |
| analyst@hbi.local     | ChangeMe123!    | analyst   |
| clinician@hbi.local   | ChangeMe123!    | clinician |
| finance@hbi.local     | ChangeMe123!    | finance   |
| viewer@hbi.local      | ChangeMe123!    | viewer    |

## API Surface

See `docs/API.md` for the full list. Highlights:

- `POST /api/v1/auth/login`
- `GET  /api/v1/analytics/kpis`
- `GET  /api/v1/analytics/trends/visits`
- `GET  /api/v1/analytics/payer-mix`
- `GET  /api/v1/analytics/diagnosis-trends`
- `GET  /api/v1/analytics/provider-outcomes`
- `GET  /api/v1/analytics/denial-trends`
- `GET  /api/v1/reports/executive-summary`
- `GET  /api/v1/extracts/encounters.csv`
- `POST /api/v1/predict/readmission`

## Running Tests

```bash
cd backend
pip install -r requirements.txt
pytest
```

## Security Notes

- All passwords are bcrypt-hashed
- JWT secrets come from environment only; no hardcoded secrets
- Role-based access: extract endpoints require `analyst+`, predictions require `clinician+`, revenue reports require `finance+`
- Viewer-role CSV exports receive masked provider names
- Every login, export, and prediction writes to the immutable `audit_logs` table with IP + request metadata
- See `docs/SECURITY.md` for a HIPAA-inspired mapping and what would be required for actual certification

## Status

MIT-licensed portfolio project. PRs and issues welcome.
