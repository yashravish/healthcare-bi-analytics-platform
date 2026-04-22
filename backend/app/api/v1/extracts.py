"""Data extract / CSV export endpoints."""

import csv
import io
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import StreamingResponse

from app.api.deps import CurrentUserDep, DbSession, get_client_ip, require_role
from app.core.roles import Role
from app.schemas.analytics import DateRangeFilter
from app.services import analytics as svc
from app.services.audit import record_event

router = APIRouter(dependencies=[Depends(require_role(Role.ANALYST))])


def _mask_if_viewer(rows: list[dict], role: str) -> list[dict]:
    """Mask provider name column for non-privileged roles."""
    if role in {Role.ADMIN.value, Role.ANALYST.value, Role.CLINICIAN.value}:
        return rows
    for r in rows:
        r["provider"] = "REDACTED"
    return rows


@router.get("/encounters.csv")
def encounters_csv(
    request: Request,
    db: DbSession,
    user: CurrentUserDep,
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    department: Optional[str] = Query(None),
    payer: Optional[str] = Query(None),
    diagnosis_category: Optional[str] = Query(None),
    provider_id: Optional[int] = Query(None),
    limit: int = Query(5000, ge=1, le=50000),
) -> StreamingResponse:
    f = DateRangeFilter(
        start_date=start_date,
        end_date=end_date,
        department=department,
        payer=payer,
        diagnosis_category=diagnosis_category,
        provider_id=provider_id,
    )
    rows = svc.extract_encounters(db, f, limit=limit)
    rows = _mask_if_viewer(rows, user.role)

    buf = io.StringIO()
    if rows:
        writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    else:
        buf.write("no_rows\n")

    record_event(
        db,
        user=user,
        action="EXTRACT_EXPORT",
        resource="encounters.csv",
        resource_id=f"rows={len(rows)}",
        ip_address=get_client_ip(request),
        details=f"filters={f.model_dump_json()}",
    )

    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="encounters.csv"'},
    )
