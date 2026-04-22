# API Reference

Base URL: `/api/v1`. Full interactive docs at `/docs` (Swagger) and `/redoc`.

Auth: `Authorization: Bearer <jwt>` after logging in.

## Auth

| Method | Path              | Role     | Description                      |
| ------ | ----------------- | -------- | -------------------------------- |
| POST   | `/auth/login`     | —        | Exchange email+password for JWT  |
| GET    | `/auth/me`        | viewer+  | Return current user profile      |

## Analytics (viewer+)

| Method | Path                              | Description                      |
| ------ | --------------------------------- | -------------------------------- |
| GET    | `/analytics/kpis`                 | Executive KPI block              |
| GET    | `/analytics/trends/visits`        | Visits trend (day/week/month)    |
| GET    | `/analytics/payer-mix`            | Payer mix by billed amount       |
| GET    | `/analytics/diagnosis-trends`     | Top-N diagnosis categories over time |
| GET    | `/analytics/provider-outcomes`    | Per-provider outcomes summary    |
| GET    | `/analytics/denial-trends`        | Monthly denial rate              |

Common filters: `start_date`, `end_date`, `department`, `payer`, `diagnosis_category`, `provider_id`.

## Reports

| Method | Path                            | Role       | Description                   |
| ------ | ------------------------------- | ---------- | ----------------------------- |
| GET    | `/reports/executive-summary`    | viewer+    | KPIs + visits trend + payers  |
| GET    | `/reports/clinical-outcomes`    | clinician+ | Diagnosis & provider outcomes |
| GET    | `/reports/revenue-cycle`        | finance+   | Payer mix + denial + KPIs     |

## Extracts

| Method | Path                                 | Role      | Description                              |
| ------ | ------------------------------------ | --------- | ---------------------------------------- |
| GET    | `/extracts/encounters.csv`           | analyst+  | CSV download; provider masked for viewer |

## Predictive

| Method | Path                         | Role       | Description                              |
| ------ | ---------------------------- | ---------- | ---------------------------------------- |
| POST   | `/predict/readmission`       | clinician+ | 30-day readmission risk score            |

Request body:

```json
{
  "age": 72,
  "sex": "M",
  "diagnosis_category": "Cardiovascular",
  "prior_visits_12mo": 3,
  "comorbidity_count": 4,
  "payer_type": "Medicare",
  "length_of_stay_days": 6
}
```

Response:

```json
{
  "risk_score": 0.61,
  "risk_tier": "MEDIUM",
  "contributing_features": ["comorbidity_count", "age", "length_of_stay_days", "prior_visits_12mo", "diagnosis_category_Cardiovascular"],
  "model_version": "1.0.0",
  "disclaimer": "This model is trained on fully synthetic data…"
}
```

## Health

| Method | Path                 | Description |
| ------ | -------------------- | ----------- |
| GET    | `/health/live`       | Liveness    |
| GET    | `/health/ready`      | DB-backed readiness |
