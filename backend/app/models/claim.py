"""Billing claim attached to an encounter."""

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Claim(Base):
    __tablename__ = "claims"

    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_id: Mapped[int] = mapped_column(
        ForeignKey("encounters.id", ondelete="CASCADE"), index=True
    )
    claim_number: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)

    payer_name: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    payer_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)

    submitted_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    denial_reason: Mapped[str] = mapped_column(String(255), nullable=True)

    billed_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    allowed_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    paid_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    patient_responsibility: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    encounter = relationship("Encounter", back_populates="claims")

    __table_args__ = (
        Index("ix_claims_submitted_status", "submitted_date", "status"),
        Index("ix_claims_payer_status", "payer_name", "status"),
    )
