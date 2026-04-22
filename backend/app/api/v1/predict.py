"""Predictive analytics endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.api.deps import CurrentUserDep, DbSession, get_client_ip, require_role
from app.core.roles import Role
from app.ml.predict import predict_readmission
from app.schemas.analytics import ReadmissionPredictionRequest, ReadmissionPredictionResponse
from app.services.audit import record_event

router = APIRouter(dependencies=[Depends(require_role(Role.CLINICIAN))])


@router.post("/readmission", response_model=ReadmissionPredictionResponse)
def readmission(
    payload: ReadmissionPredictionRequest,
    request: Request,
    user: CurrentUserDep,
    db: DbSession,
) -> ReadmissionPredictionResponse:
    try:
        result = predict_readmission(payload.model_dump())
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    record_event(
        db,
        user=user,
        action="PREDICT_READMISSION",
        resource="ml/readmission",
        resource_id=result["model_version"],
        ip_address=get_client_ip(request),
        details=f"risk_tier={result['risk_tier']}",
    )
    return ReadmissionPredictionResponse(**result)
