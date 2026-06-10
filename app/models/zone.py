from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Boolean, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Zone(Base):
    __tablename__ = "zones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    district: Mapped[str] = mapped_column(String(100), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    is_cleaned: Mapped[bool] = mapped_column(Boolean, default=False)
    pollution_level: Mapped[int] = mapped_column(Integer, default=5)  # 1-10
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    cleaned_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    cleanups: Mapped[list["Cleanup"]] = relationship("Cleanup", back_populates="zone")  # noqa
