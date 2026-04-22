"""Clinical outcome per encounter used for quality reporting."""

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Outcome(Base):
    __tablename__ = "outcomes"

    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_id: Mapped[int] = mapped_column(
        ForeignKey("encounters.id", ondelete="CASCADE"), unique=True, index=True
    )
    mortality: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    complication: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    patient_satisfaction_score: Mapped[int] = mapped_column(Integer, nullable=True)
    follow_up_scheduled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    notes: Mapped[str] = mapped_column(String(500), nullable=True)

    encounter = relationship("Encounter", back_populates="outcome")
