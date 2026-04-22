# Architecture

## Goals

- Mirror the *shape* of a hospital analytics application (Clarity-style) without
  touching proprietary systems or real PHI.
- Provide a clean separation between OLTP-style source data, a reporting/service
  layer, and a presentation layer.
- Be small enough to run on a laptop with `docker compose up`, but large enough to
  demonstrate real software engineering: RBAC, audit logging, migrations-ready
  schema, typed contracts, and tested services.

## Components

### 1. Data layer (PostgreSQL + SQLAlchemy)

Normalized schema with reference tables (`diagnoses`, `procedures`), dimension-like
tables (`patients`, `providers`), a fact-like table (`encounters`), and transactional
children (`encounter_diagnoses`, `encounter_procedures`, `claims`, `outcomes`).

See `docs/SCHEMA.md`.

### 2. Service layer (Python)

`app/services/analytics.py` owns all reporting math. Routes never build SQL
directly; they call service functions so the same logic is reusable from:

- HTTP routers
- Future scheduled jobs (cron/Airflow)
- Data-extract endpoints

### 3. API layer (FastAPI)

- `app/api/v1/` — versioned routers
- `app/api/deps.py` — auth, DB session, RBAC dependencies
- OpenAPI docs auto-generated at `/docs` (Swagger UI) and `/redoc`

### 4. ML layer (scikit-learn)

- `app/ml/train.py` — synthesizes 20k labelled rows and fits a
  `Pipeline(ColumnTransformer -> RandomForestClassifier)`
- Artifact persisted to `app/ml/artifacts/readmission_model.joblib`
- `app/ml/predict.py` loads the artifact lazily and returns a risk tier
- `POST /api/v1/predict/readmission` wraps the inference and records an audit event

### 5. UI layer (Next.js 14)

- App Router with four dashboards: Executive, Clinical, Revenue, Reports
- Tailwind for styling, Recharts for visualizations, SWR for data fetching
- `src/lib/api.ts` is the typed fetch wrapper; JWT is stored in `localStorage` and
  attached via `Authorization: Bearer <token>`

### 6. Cross-cutting concerns

- **Config:** `pydantic-settings`-driven `.env` handling; no secrets in source
- **Auth:** OAuth2 password flow for Swagger compatibility, bcrypt password hashing
- **RBAC:** enum + hierarchy in `app/core/roles.py`, enforced via `require_role`
- **Audit:** `audit_logs` table; events are written from auth, extract, and predict
- **Observability:** `request_context` middleware logs request id + duration; every
  response carries `x-request-id`

## Data Flow Examples

### KPI card on the Executive dashboard

1. React page calls `GET /api/v1/analytics/kpis?department=Cardiology&...`
2. FastAPI validates filters (Pydantic), checks JWT, runs `svc.compute_kpis`
3. Service issues 2 SQL queries (encounter counts/averages, claim sums) joined on
   Encounter with filter predicates
4. Pydantic response model is serialized to JSON and consumed by Recharts/KPI cards

### CSV data extract

1. Analyst sets filters, clicks Download
2. Browser fetches `/api/v1/extracts/encounters.csv?...`
3. Backend validates role (`analyst+`), runs `svc.extract_encounters`, streams CSV
4. `audit_logs` row is inserted: user, action=`EXTRACT_EXPORT`, row count, IP

## Extensibility

- Swap `init_db.py` for Alembic migrations when the schema stabilizes
- Add a `etl/` package for scheduled rollups into a star schema (e.g. daily
  `fact_encounter_daily` mart)
- Add a `predictions` table to persist every inference for drift monitoring
