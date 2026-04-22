"""Analytics service - SQL-backed reporting calculations."""

from datetime import date
from typing import Optional

from sqlalchemy import and_, case, func, select
from sqlalchemy.orm import Session

from app.models.claim import Claim
from app.models.diagnosis import Diagnosis, EncounterDiagnosis
from app.models.encounter import Encounter
from app.models.outcome import Outcome
from app.models.provider import Provider
from app.schemas.analytics import (
    DateRangeFilter,
    DenialTrendItem,
    DiagnosisTrendItem,
    KPIResponse,
    PayerMixItem,
    ProviderOutcomeItem,
    TrendPoint,
    TrendResponse,
)


def _apply_encounter_filters(stmt, f: DateRangeFilter):
    if f.start_date:
        stmt = stmt.where(Encounter.admission_date >= f.start_date)
    if f.end_date:
        stmt = stmt.where(Encounter.admission_date <= f.end_date)
    if f.department:
        stmt = stmt.where(Encounter.department == f.department)
    if f.provider_id:
        stmt = stmt.where(Encounter.provider_id == f.provider_id)
    return stmt


def compute_kpis(db: Session, f: DateRangeFilter) -> KPIResponse:
    enc_stmt = select(
        func.count(Encounter.id).label("visits"),
        func.count(func.distinct(Encounter.patient_id)).label("unique_patients"),
        func.coalesce(func.avg(Encounter.length_of_stay_days), 0).label("avg_los"),
        func.coalesce(
            func.avg(case((Encounter.was_readmission_30d.is_(True), 1.0), else_=0.0)), 0
        ).label("readmit_rate"),
    )
    enc_stmt = _apply_encounter_filters(enc_stmt, f)
    enc_row = db.execute(enc_stmt).one()

    claims_stmt = select(
        func.coalesce(func.sum(Claim.billed_amount), 0),
        func.coalesce(func.sum(Claim.paid_amount), 0),
        func.count(Claim.id),
        func.coalesce(
            func.sum(case((Claim.status == "DENIED", 1), else_=0)), 0
        ),
    ).join(Encounter, Claim.encounter_id == Encounter.id)
    claims_stmt = _apply_encounter_filters(claims_stmt, f)
    if f.payer:
        claims_stmt = claims_stmt.where(Claim.payer_name == f.payer)
    billed, paid, total_claims, denied = db.execute(claims_stmt).one()

    denied_pct = (float(denied) / total_claims * 100.0) if total_claims else 0.0
    collection_rate = (float(paid) / float(billed) * 100.0) if float(billed) > 0 else 0.0

    return KPIResponse(
        total_visits=int(enc_row.visits or 0),
        unique_patients=int(enc_row.unique_patients or 0),
        avg_length_of_stay_days=round(float(enc_row.avg_los or 0), 2),
        readmission_rate_pct=round(float(enc_row.readmit_rate or 0) * 100.0, 2),
        total_billed_revenue=round(float(billed), 2),
        total_paid_revenue=round(float(paid), 2),
        denied_claims_pct=round(denied_pct, 2),
        collection_rate_pct=round(collection_rate, 2),
    )


def visits_trend(db: Session, f: DateRangeFilter, granularity: str = "month") -> TrendResponse:
    bucket = func.date_trunc(granularity, Encounter.admission_date).label("period")
    stmt = select(bucket, func.count(Encounter.id)).group_by(bucket).order_by(bucket)
    stmt = _apply_encounter_filters(stmt, f)
    rows = db.execute(stmt).all()
    points = [TrendPoint(period=str(r[0].date()) if r[0] else "", value=float(r[1])) for r in rows]
    return TrendResponse(metric="visits", granularity=granularity, points=points)


def payer_mix(db: Session, f: DateRangeFilter) -> list[PayerMixItem]:
    stmt = (
        select(
            Claim.payer_name,
            Claim.payer_type,
            func.count(Claim.id),
            func.coalesce(func.sum(Claim.billed_amount), 0),
            func.coalesce(func.sum(Claim.paid_amount), 0),
        )
        .join(Encounter, Claim.encounter_id == Encounter.id)
        .group_by(Claim.payer_name, Claim.payer_type)
    )
    stmt = _apply_encounter_filters(stmt, f)
    rows = db.execute(stmt).all()
    total = sum(float(r[3]) for r in rows) or 1.0
    return [
        PayerMixItem(
            payer_name=r[0],
            payer_type=r[1],
            encounter_count=int(r[2]),
            billed_amount=round(float(r[3]), 2),
            paid_amount=round(float(r[4]), 2),
            share_pct=round(float(r[3]) / total * 100.0, 2),
        )
        for r in rows
    ]


def diagnosis_trends(
    db: Session, f: DateRangeFilter, top_n: int = 10
) -> list[DiagnosisTrendItem]:
    top_stmt = (
        select(Diagnosis.category, func.count(EncounterDiagnosis.id).label("c"))
        .join(EncounterDiagnosis, EncounterDiagnosis.diagnosis_id == Diagnosis.id)
        .join(Encounter, Encounter.id == EncounterDiagnosis.encounter_id)
        .group_by(Diagnosis.category)
        .order_by(func.count(EncounterDiagnosis.id).desc())
        .limit(top_n)
    )
    top_stmt = _apply_encounter_filters(top_stmt, f)
    top_cats = [row[0] for row in db.execute(top_stmt).all()]

    if not top_cats:
        return []

    bucket = func.date_trunc("month", Encounter.admission_date).label("period")
    stmt = (
        select(Diagnosis.category, bucket, func.count(EncounterDiagnosis.id))
        .join(EncounterDiagnosis, EncounterDiagnosis.diagnosis_id == Diagnosis.id)
        .join(Encounter, Encounter.id == EncounterDiagnosis.encounter_id)
        .where(Diagnosis.category.in_(top_cats))
        .group_by(Diagnosis.category, bucket)
        .order_by(Diagnosis.category, bucket)
    )
    stmt = _apply_encounter_filters(stmt, f)
    rows = db.execute(stmt).all()
    return [
        DiagnosisTrendItem(
            category=r[0], period=str(r[1].date()) if r[1] else "", count=int(r[2])
        )
        for r in rows
    ]


def provider_outcomes(db: Session, f: DateRangeFilter) -> list[ProviderOutcomeItem]:
    stmt = (
        select(
            Provider.id,
            Provider.first_name,
            Provider.last_name,
            Provider.specialty,
            Provider.department,
            func.count(Encounter.id),
            func.coalesce(
                func.avg(case((Encounter.was_readmission_30d.is_(True), 1.0), else_=0.0)), 0
            ),
            func.coalesce(
                func.avg(case((Outcome.complication.is_(True), 1.0), else_=0.0)), 0
            ),
            func.coalesce(func.avg(Encounter.length_of_stay_days), 0),
        )
        .join(Encounter, Encounter.provider_id == Provider.id)
        .outerjoin(Outcome, Outcome.encounter_id == Encounter.id)
        .group_by(Provider.id)
        .order_by(func.count(Encounter.id).desc())
    )
    stmt = _apply_encounter_filters(stmt, f)
    rows = db.execute(stmt).all()
    return [
        ProviderOutcomeItem(
            provider_id=int(r[0]),
            provider_name=f"{r[1]} {r[2]}",
            specialty=r[3],
            department=r[4],
            encounter_count=int(r[5]),
            readmission_rate_pct=round(float(r[6]) * 100.0, 2),
            complication_rate_pct=round(float(r[7]) * 100.0, 2),
            avg_los_days=round(float(r[8]), 2),
        )
        for r in rows
    ]


def denial_trends(db: Session, f: DateRangeFilter) -> list[DenialTrendItem]:
    bucket = func.date_trunc("month", Claim.submitted_date).label("period")
    stmt = (
        select(
            bucket,
            func.count(Claim.id),
            func.coalesce(func.sum(case((Claim.status == "DENIED", 1), else_=0)), 0),
        )
        .join(Encounter, Claim.encounter_id == Encounter.id)
        .group_by(bucket)
        .order_by(bucket)
    )
    stmt = _apply_encounter_filters(stmt, f)
    rows = db.execute(stmt).all()
    out = []
    for r in rows:
        submitted = int(r[1] or 0)
        denied = int(r[2] or 0)
        rate = (denied / submitted * 100.0) if submitted else 0.0
        out.append(
            DenialTrendItem(
                period=str(r[0].date()) if r[0] else "",
                submitted_count=submitted,
                denied_count=denied,
                denial_rate_pct=round(rate, 2),
            )
        )
    return out


def extract_encounters(
    db: Session,
    f: DateRangeFilter,
    limit: int = 5000,
) -> list[dict]:
    """Row-level extract for the Data Extract / Report Center."""
    stmt = (
        select(
            Encounter.id,
            Encounter.admission_date,
            Encounter.discharge_date,
            Encounter.department,
            Encounter.encounter_type,
            Encounter.length_of_stay_days,
            Encounter.was_readmission_30d,
            Encounter.total_charges,
            Provider.first_name,
            Provider.last_name,
            Provider.specialty,
        )
        .join(Provider, Provider.id == Encounter.provider_id)
        .order_by(Encounter.admission_date.desc())
        .limit(limit)
    )
    stmt = _apply_encounter_filters(stmt, f)
    rows = db.execute(stmt).all()
    return [
        {
            "encounter_id": r[0],
            "admission_date": r[1].isoformat() if r[1] else None,
            "discharge_date": r[2].isoformat() if r[2] else None,
            "department": r[3],
            "encounter_type": r[4],
            "length_of_stay_days": r[5],
            "was_readmission_30d": r[6],
            "total_charges": float(r[7] or 0),
            "provider": f"{r[8]} {r[9]}",
            "specialty": r[10],
        }
        for r in rows
    ]
