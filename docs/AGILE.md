# Agile / Project Management Artifacts

## Issue Board Categories (GitHub Projects)

- `backlog` — prioritized but unscheduled
- `sprint` — committed for the current two-week cycle
- `in-progress` — actively being built
- `in-review` — PR open, awaiting review
- `done` — merged & deployed

## Labels

`type/feature`, `type/bug`, `type/chore`, `type/docs`, `area/backend`,
`area/frontend`, `area/ml`, `area/data`, `priority/p0`, `priority/p1`,
`priority/p2`, `role/analyst-impact`, `role/clinician-impact`.

## Milestones

| # | Milestone               | Exit criteria                                                     |
| - | ----------------------- | ----------------------------------------------------------------- |
| 1 | Schema + seed ready     | `docker compose up` produces a loaded DB with ≥5k encounters      |
| 2 | Auth + RBAC             | JWT login, role hierarchy, audit log writes on login/export       |
| 3 | Executive dashboard v1  | KPIs, visits trend, payer mix rendering with filters              |
| 4 | Clinical dashboard v1   | Diagnosis trends + provider outcomes                              |
| 5 | Revenue dashboard v1    | Payer mix chart + denial trend + collection table                 |
| 6 | CSV extract + audit     | Analyst can export; audit row written; viewer is masked           |
| 7 | Readmission model v1    | Training script persists artifact; `/predict/readmission` works   |
| 8 | Test coverage           | Auth, analytics service, API, and ML covered by pytest            |
| 9 | Docs + demo polish      | README, architecture, schema, API, security, user guide           |

## Sample Backlog / Sprint Plan (2-week sprint)

### Sprint 1: Foundations
- [HBI-1] Define SQLAlchemy models for the domain (`area/backend`, `p0`)
- [HBI-2] Build synthetic data seeder with 2k patients / 8k encounters (`area/data`)
- [HBI-3] Add FastAPI app skeleton + health endpoints
- [HBI-4] Implement JWT auth, user seeding, password hashing
- [HBI-5] Implement RBAC dependency + audit-log service
- [HBI-6] Unit tests for auth flow and RBAC

### Sprint 2: Dashboards & Reporting
- [HBI-7] `/analytics/kpis`, `/trends/visits`, `/payer-mix` endpoints
- [HBI-8] Diagnosis & provider outcomes endpoints + service tests
- [HBI-9] Next.js app shell + login page
- [HBI-10] Executive dashboard with SWR + Recharts
- [HBI-11] Clinical dashboard
- [HBI-12] Revenue dashboard

### Sprint 3: Extracts & Prediction
- [HBI-13] CSV extract endpoint with role-based masking
- [HBI-14] Data Extract / Report Center UI
- [HBI-15] Train readmission model on synthetic data
- [HBI-16] `/predict/readmission` endpoint + clinician UI widget
- [HBI-17] Integration tests for extract + predict
- [HBI-18] Documentation pass (README, ARCH, SECURITY, USER)

## Example Tickets

**[HBI-13] CSV extract with role-based masking**
> *As an analyst* I want to download filtered encounter data as CSV *so that* I
> can feed external BI tools. *Acceptance:* Analyst+ role succeeds, Viewer is
> blocked, the response is `text/csv`, an audit row is written with the filter
> payload, and the file includes at least `encounter_id`, `admission_date`,
> `department`, `total_charges`.

**[HBI-15] Train and persist readmission model**
> *As a platform engineer* I want a reproducible training script *so that* we
> have a versioned joblib artifact. *Acceptance:* `python -m app.ml.train`
> produces `app/ml/artifacts/readmission_model.joblib` and a sibling JSON with
> metadata, ROC AUC > 0.65 on held-out synthetic data.

## Commit-Message Convention

```
<type>(<area>): <subject>

<body>
```

- **type:** `feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `perf`
- **area:** `backend`, `frontend`, `ml`, `infra`, `docs`
- Keep subject ≤ 72 chars, imperative mood.

Examples:

- `feat(backend): add denial-trend analytics endpoint`
- `fix(frontend): correct payer-mix share calculation`
- `test(ml): roundtrip training and inference`
- `docs(architecture): document request flow`

## Definition of Done

- Code merged to `main` with green CI
- Unit or integration test added/updated
- Relevant docs updated (README, API.md, SCHEMA.md)
- Manual smoke check on localhost
- Acceptance criteria on the ticket are checked
