"""Encounter / visit record - the analytic fact table of the application."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Encounter(Base):
    __tablename__ = "encounters"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"), index=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("providers.id"), index=True)

    encounter_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)  # inpatient/outpatient/ed
    department: Mapped[str] = mapped_column(String(128), nullable=False, index=True)

    admission_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    discharge_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    length_of_stay_days: Mapped[int] = mapped_column(Integer, nullable=True, index=True)

    discharge_disposition: Mapped[str] = mapped_column(String(64), nullable=True)
    was_readmission_30d: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)

    total_charges: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    patient = relationship("Patient", back_populates="encounters")
    provider = relationship("Provider", back_populates="encounters")
    diagnoses = relationship(
        "EncounterDiagnosis", back_populates="encounter", cascade="all, delete-orphan"
    )
    procedures = relationship(
        "EncounterProcedure", back_populates="encounter", cascade="all, delete-orphan"
    )
    claims = relationship("Claim", back_populates="encounter", cascade="all, delete-orphan")
    outcome = relationship("Outcome", back_populates="encounter", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_encounters_admission_dept", "admission_date", "department"),
        Index("ix_encounters_patient_admission", "patient_id", "admission_date"),
    )
