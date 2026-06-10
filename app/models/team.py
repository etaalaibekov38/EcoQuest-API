from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    emoji: Mapped[str] = mapped_column(String(10), default="🌿")
    district: Mapped[str] = mapped_column(String(100), nullable=False)
    max_members: Mapped[int] = mapped_column(Integer, default=10)
    is_open: Mapped[bool] = mapped_column(Boolean, default=True)
    total_points: Mapped[int] = mapped_column(Integer, default=0)
    zones_cleaned: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    members: Mapped[list["User"]] = relationship("User", back_populates="team", foreign_keys="User.team_id")  # noqa
    cleanups: Mapped[list["Cleanup"]] = relationship("Cleanup", back_populates="team")  # noqa
