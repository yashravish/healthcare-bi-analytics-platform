"""Patient demographic record (synthetic)."""

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(primary_key=True)
    mrn: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    sex: Mapped[str] = mapped_column(String(1), nullable=False)
    race: Mapped[str] = mapped_column(String(64), nullable=True)
    ethnicity: Mapped[str] = mapped_column(String(64), nullable=True)
    zip_code: Mapped[str] = mapped_column(String(10), nullable=True)
    primary_payer: Mapped[str] = mapped_column(String(64), nullable=True, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    encounters = relationship("Encounter", back_populates="patient", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_patients_last_first", "last_name", "first_name"),
    )
