"""API v1 package."""

from fastapi import APIRouter

from app.api.v1 import analytics, auth, extracts, health, predict, reports

api_router = APIRouter()
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(extracts.router, prefix="/extracts", tags=["extracts"])
api_router.include_router(predict.router, prefix="/predict", tags=["predict"])
