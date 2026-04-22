"""Schemas for analytics, reporting, and predictive endpoints."""

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DateRangeFilter(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    department: Optional[str] = None
    payer: Optional[str] = None
    diagnosis_category: Optional[str] = None
    provider_id: Optional[int] = None


class KPIResponse(BaseModel):
    total_visits: int
    unique_patients: int
    avg_length_of_stay_days: float
    readmission_rate_pct: float
    total_billed_revenue: float
    total_paid_revenue: float
    denied_claims_pct: float
    collection_rate_pct: float


class TrendPoint(BaseModel):
    period: str
    value: float


class TrendResponse(BaseModel):
    metric: str
    granularity: str
    points: list[TrendPoint]


class PayerMixItem(BaseModel):
    payer_name: str
    payer_type: str
    encounter_count: int
    billed_amount: float
    paid_amount: float
    share_pct: float


class DiagnosisTrendItem(BaseModel):
    category: str
    period: str
    count: int


class ProviderOutcomeItem(BaseModel):
    provider_id: int
    provider_name: str
    specialty: str
    department: str
    encounter_count: int
    readmission_rate_pct: float
    complication_rate_pct: float
    avg_los_days: float


class DenialTrendItem(BaseModel):
    period: str
    submitted_count: int
    denied_count: int
    denial_rate_pct: float


class ReadmissionPredictionRequest(BaseModel):
    age: int = Field(ge=0, le=120)
    sex: str = Field(pattern="^[MF]$")
    diagnosis_category: str
    prior_visits_12mo: int = Field(ge=0, le=50)
    comorbidity_count: int = Field(ge=0, le=20)
    payer_type: str
    length_of_stay_days: int = Field(ge=0, le=365)


class ReadmissionPredictionResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    risk_score: float = Field(ge=0.0, le=1.0)
    risk_tier: str
    contributing_features: list[str]
    model_version: str
    disclaimer: str
