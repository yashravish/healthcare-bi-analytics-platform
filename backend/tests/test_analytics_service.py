"""Service-layer unit tests for reporting calculations."""

from app.schemas.analytics import DateRangeFilter
from app.services import analytics as svc


def test_compute_kpis_basic(seeded, db):
    kpis = svc.compute_kpis(db, DateRangeFilter())
    assert kpis.total_visits == 1
    assert kpis.unique_patients == 1
    assert kpis.avg_length_of_stay_days == 4.0
    assert kpis.readmission_rate_pct == 100.0
    assert kpis.total_billed_revenue == 15000.0
    assert kpis.total_paid_revenue == 3800.0
    assert kpis.denied_claims_pct == 50.0


def test_payer_mix(seeded, db):
    mix = svc.payer_mix(db, DateRangeFilter())
    assert len(mix) == 1
    assert mix[0].payer_name == "Medicare"
    assert mix[0].billed_amount == 15000.0
    assert round(mix[0].share_pct, 1) == 100.0


def test_extract_encounters_row_shape(seeded, db):
    rows = svc.extract_encounters(db, DateRangeFilter(), limit=50)
    assert len(rows) == 1
    assert set(
        [
            "encounter_id",
            "admission_date",
            "department",
            "length_of_stay_days",
            "was_readmission_30d",
            "total_charges",
            "provider",
        ]
    ).issubset(rows[0].keys())


def test_filter_by_department_excludes_non_matching(seeded, db):
    kpis = svc.compute_kpis(db, DateRangeFilter(department="Oncology"))
    assert kpis.total_visits == 0
    assert kpis.readmission_rate_pct == 0.0
    assert kpis.collection_rate_pct == 0.0

