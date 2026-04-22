"""Analytics endpoints powering the dashboards."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.api.deps import CurrentUserDep, DbSession, require_role
from app.core.roles import Role
from app.schemas.analytics import (
    DateRangeFilter,
    DenialTrendItem,
    DiagnosisTrendItem,
    KPIResponse,
    PayerMixItem,
    ProviderOutcomeItem,
    TrendResponse,
)
from app.services import analytics as svc

router = APIRouter(dependencies=[Depends(require_role(Role.VIEWER))])


def _filter(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    department: Optional[str] = Query(None),
    payer: Optional[str] = Query(None),
    diagnosis_category: Optional[str] = Query(None),
    provider_id: Optional[int] = Query(None),
) -> DateRangeFilter:
    return DateRangeFilter(
        start_date=start_date,
        end_date=end_date,
        department=department,
        payer=payer,
        diagnosis_category=diagnosis_category,
        provider_id=provider_id,
    )


@router.get("/kpis", response_model=KPIResponse)
def kpis(db: DbSession, _user: CurrentUserDep, f: DateRangeFilter = Depends(_filter)) -> KPIResponse:
    return svc.compute_kpis(db, f)


@router.get("/trends/visits", response_model=TrendResponse)
def visits(
    db: DbSession,
    _user: CurrentUserDep,
    f: DateRangeFilter = Depends(_filter),
    granularity: str = Query("month", pattern="^(day|week|month)$"),
) -> TrendResponse:
    return svc.visits_trend(db, f, granularity=granularity)


@router.get("/payer-mix", response_model=list[PayerMixItem])
def payer_mix(
    db: DbSession, _user: CurrentUserDep, f: DateRangeFilter = Depends(_filter)
) -> list[PayerMixItem]:
    return svc.payer_mix(db, f)


@router.get("/diagnosis-trends", response_model=list[DiagnosisTrendItem])
def diagnosis_trends(
    db: DbSession,
    _user: CurrentUserDep,
    f: DateRangeFilter = Depends(_filter),
    top_n: int = Query(10, ge=1, le=50),
) -> list[DiagnosisTrendItem]:
    return svc.diagnosis_trends(db, f, top_n=top_n)


@router.get("/provider-outcomes", response_model=list[ProviderOutcomeItem])
def provider_outcomes(
    db: DbSession,
    _user: CurrentUserDep,
    f: DateRangeFilter = Depends(_filter),
) -> list[ProviderOutcomeItem]:
    return svc.provider_outcomes(db, f)


@router.get("/denial-trends", response_model=list[DenialTrendItem])
def denial_trends(
    db: DbSession,
    _user: CurrentUserDep,
    f: DateRangeFilter = Depends(_filter),
) -> list[DenialTrendItem]:
    return svc.denial_trends(db, f)
