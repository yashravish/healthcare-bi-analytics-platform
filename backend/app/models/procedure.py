"""Procedure reference + encounter-procedure association."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Procedure(Base):
    __tablename__ = "procedures"

    id: Mapped[int] = mapped_column(primary_key=True)
    cpt_code: Mapped[str] = mapped_column(String(16), unique=True, index=True, nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)

    encounters = relationship("EncounterProcedure", back_populates="procedure")


class EncounterProcedure(Base):
    __tablename__ = "encounter_procedures"

    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_id: Mapped[int] = mapped_column(
        ForeignKey("encounters.id", ondelete="CASCADE"), index=True
    )
    procedure_id: Mapped[int] = mapped_column(ForeignKey("procedures.id"), index=True)
    performed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    charge_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)

    encounter = relationship("Encounter", back_populates="procedures")
    procedure = relationship("Procedure", back_populates="encounters")
