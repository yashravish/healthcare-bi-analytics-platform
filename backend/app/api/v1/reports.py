"""Pre-packaged report endpoints."""

from fastapi import APIRouter, Depends

from app.api.deps import CurrentUserDep, DbSession, require_role
from app.api.v1.analytics import _filter
from app.core.roles import Role
from app.schemas.analytics import DateRangeFilter
from app.services import analytics as svc

router = APIRouter(dependencies=[Depends(require_role(Role.VIEWER))])


@router.get("/executive-summary")
def executive_summary(
    db: DbSession, _user: CurrentUserDep, f: DateRangeFilter = Depends(_filter)
) -> dict:
    return {
        "kpis": svc.compute_kpis(db, f),
        "visits_trend": svc.visits_trend(db, f, "month"),
        "payer_mix": svc.payer_mix(db, f),
    }


@router.get(
    "/clinical-outcomes",
    dependencies=[Depends(require_role(Role.CLINICIAN))],
)
def clinical_outcomes(
    db: DbSession,
    _user: CurrentUserDep,
    f: DateRangeFilter = Depends(_filter),
) -> dict:
    return {
        "diagnosis_trends": svc.diagnosis_trends(db, f),
        "provider_outcomes": svc.provider_outcomes(db, f),
    }


@router.get(
    "/revenue-cycle",
    dependencies=[Depends(require_role(Role.FINANCE))],
)
def revenue_cycle(
    db: DbSession,
    _user: CurrentUserDep,
    f: DateRangeFilter = Depends(_filter),
) -> dict:
    return {
        "payer_mix": svc.payer_mix(db, f),
        "denial_trends": svc.denial_trends(db, f),
        "kpis": svc.compute_kpis(db, f),
    }
