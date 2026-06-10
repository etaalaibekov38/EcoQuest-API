from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Cleanup(Base):
    __tablename__ = "cleanups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    trash_kg: Mapped[float] = mapped_column(Float, default=0.0)
    participants_count: Mapped[int] = mapped_column(Integer, default=1)
    points_earned: Mapped[int] = mapped_column(Integer, default=0)
    notes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    zone_id: Mapped[int] = mapped_column(Integer, ForeignKey("zones.id"), nullable=False)
    team_id: Mapped[int] = mapped_column(Integer, ForeignKey("teams.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

    zone: Mapped["Zone"] = relationship("Zone", back_populates="cleanups")  # noqa
    team: Mapped["Team"] = relationship("Team", back_populates="cleanups")  # noqa
    user: Mapped["User"] = relationship("User", back_populates="cleanups")  # noqa
