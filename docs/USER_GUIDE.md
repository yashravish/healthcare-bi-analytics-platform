# End-User Guide

## Getting in

1. Navigate to `http://localhost:3000/login`.
2. Enter one of the demo credentials (see README).
3. You will land on the Executive Overview dashboard.

## Dashboards

### Executive Overview
Eight KPI tiles (volume, readmission %, billed, denied %, unique patients, avg LOS,
collection %, total paid), a visit-volume trend line, and a payer-mix pie chart.

### Clinical Outcomes
- Diagnosis category trend (multi-line, monthly)
- Provider outcomes table (encounters, readmit %, complication %, avg LOS)
- **30-Day Readmission Risk Estimator** — enter patient features and get a risk
  tier (LOW / MEDIUM / HIGH). Requires clinician role or above.

### Revenue Cycle
- Billed vs Paid bar chart by payer
- Denial-rate trend with submitted-claim volume overlay
- Collection detail table with per-payer collection percentage

### Data Extract / Report Center
Apply filters, click **Download CSV** to export encounter rows. Exports are
recorded in the audit log. Viewer-role exports mask the provider name.

## Filters
All dashboards accept the same four filters: start date, end date, department,
payer. Click **Apply** to re-fetch.

## Troubleshooting
- **Sign-in fails:** confirm the backend is running at `:8000`, check browser
  console.
- **Charts blank:** seed data must be loaded. In Docker this happens on first
  boot; locally run `python -m app.seed.seed`.
- **Risk model returns 503:** run `python -m app.ml.train` to produce the joblib
  artifact.
