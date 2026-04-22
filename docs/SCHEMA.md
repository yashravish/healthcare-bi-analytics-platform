# Database Schema

All tables are PostgreSQL-native; the application also runs on SQLite for the
automated test suite.

## Tables

### `users`
Application users with role + bcrypt password hash.

| Column           | Type          | Notes                                            |
| ---------------- | ------------- | ------------------------------------------------ |
| id               | PK bigserial  |                                                  |
| email            | varchar(255)  | UNIQUE, indexed                                  |
| full_name        | varchar(255)  |                                                  |
| hashed_password  | varchar(255)  | bcrypt                                           |
| role             | varchar(32)   | admin/analyst/clinician/finance/viewer, indexed  |
| is_active        | boolean       |                                                  |
| created_at/updated_at | timestamptz |                                               |

### `patients`
Synthetic patient demographics.

| Column            | Type          | Notes                                  |
| ----------------- | ------------- | -------------------------------------- |
| id                | PK            |                                        |
| mrn               | varchar(32)   | UNIQUE, indexed (synthetic MRN)        |
| first_name/last_name | varchar(100) | composite index (last, first)      |
| date_of_birth     | date          |                                        |
| sex               | char(1)       | M/F                                    |
| race, ethnicity, zip_code | varchar |                                      |
| primary_payer     | varchar(64)   | indexed                                |

### `providers`
Treating physician/NP.

| Column            | Type          | Notes                                  |
| ----------------- | ------------- | -------------------------------------- |
| id, npi, first/last, specialty, department | ...   | specialty + department indexed |

### `encounters` (primary fact table)

| Column                 | Type        | Notes                                         |
| ---------------------- | ----------- | --------------------------------------------- |
| id                     | PK          |                                               |
| patient_id             | FK patients | index                                         |
| provider_id            | FK providers| index                                         |
| encounter_type         | varchar     | inpatient/outpatient/ed, indexed              |
| department             | varchar     | indexed                                       |
| admission_date         | timestamptz | indexed, partial index on (admission_date, department) |
| discharge_date         | timestamptz |                                               |
| length_of_stay_days    | int         | indexed                                       |
| discharge_disposition  | varchar     |                                               |
| was_readmission_30d    | boolean     | indexed; denormalized to keep queries cheap   |
| total_charges          | numeric(12,2) |                                             |

Composite index: `(patient_id, admission_date)` speeds longitudinal queries.

### `diagnoses` + `encounter_diagnoses`
Many-to-many with primary-diagnosis flag and sequence number. `diagnoses.category`
is indexed to drive the Clinical dashboard.

### `procedures` + `encounter_procedures`
Many-to-many with performed_at timestamp and charge amount.

### `claims`

| Column                | Type             | Notes                                  |
| --------------------- | ---------------- | -------------------------------------- |
| id, encounter_id, claim_number | ...     | claim_number UNIQUE                    |
| payer_name, payer_type| varchar          | indexed                                |
| submitted_date        | date             | indexed                                |
| status                | varchar          | PAID/PARTIAL/DENIED/PENDING, indexed   |
| denial_reason         | varchar          |                                        |
| billed_amount/allowed_amount/paid_amount/patient_responsibility | numeric(12,2) | |

Composite indexes: `(submitted_date, status)`, `(payer_name, status)`.

### `outcomes`
One row per encounter (unique FK): mortality, complication, satisfaction score,
follow-up flag, free-text notes (kept short).

### `audit_logs`
Immutable event log: user, action, resource, resource_id, ip, details, timestamp
(indexed for time-range queries).

## Why these indexes?

- `admission_date` drives every dashboard filter → always indexed.
- `department`, `payer_name`, `provider_id`, `diagnosis.category` are the common
  grouping columns → indexed directly.
- `(submitted_date, status)` supports the revenue-cycle denial-trend query.
- `was_readmission_30d` is denormalized so the readmission KPI is a single aggregate
  scan instead of a correlated subquery — acceptable because it is computed during
  ingest/seed and stays in sync.

## Sample reporting queries

Total billed revenue by payer (last 90 days):

```sql
SELECT c.payer_name, SUM(c.billed_amount) AS billed
FROM claims c
JOIN encounters e ON e.id = c.encounter_id
WHERE e.admission_date >= NOW() - INTERVAL '90 days'
GROUP BY c.payer_name
ORDER BY billed DESC;
```

30-day readmission rate by department:

```sql
SELECT department,
       AVG(CASE WHEN was_readmission_30d THEN 1.0 ELSE 0.0 END) * 100 AS readmission_rate_pct
FROM encounters
WHERE admission_date >= NOW() - INTERVAL '1 year'
GROUP BY department
ORDER BY readmission_rate_pct DESC;
```

Top 10 diagnosis categories by monthly volume:

```sql
SELECT d.category,
       DATE_TRUNC('month', e.admission_date) AS period,
       COUNT(*) AS volume
FROM encounter_diagnoses ed
JOIN diagnoses d  ON d.id = ed.diagnosis_id
JOIN encounters e ON e.id = ed.encounter_id
GROUP BY d.category, period
ORDER BY period, volume DESC;
```
