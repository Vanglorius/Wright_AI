"""PriceMonitor and MonitorCheck models."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from faregenie.app.models.base import Base


class PriceMonitor(Base):
    __tablename__ = "price_monitors"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    analysis_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("analyses.id", ondelete="SET NULL"),
        nullable=True,
    )
    origin_iata: Mapped[str] = mapped_column(String(3), nullable=False)
    destination_iata: Mapped[str] = mapped_column(String(3), nullable=False)
    departure_date: Mapped[str] = mapped_column(String(10), nullable=False)
    return_date: Mapped[str | None] = mapped_column(String(10))
    cabin_class: Mapped[str] = mapped_column(String(20), default="economy")
    baseline_price: Mapped[float] = mapped_column(Float, nullable=False)
    alert_threshold_pct: Mapped[float] = mapped_column(Float, default=5.0)
    alert_threshold_abs: Mapped[float | None] = mapped_column(Float)
    status: Mapped[str] = mapped_column(
        String(20), default="active", server_default="active", nullable=False, index=True
    )
    check_schedule: Mapped[dict | None] = mapped_column(JSONB)
    notify_email: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    notify_push: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Relationships
    user = relationship("User", back_populates="monitors")
    analysis = relationship("Analysis", back_populates="monitor")
    checks = relationship("MonitorCheck", back_populates="monitor", lazy="selectin")


class MonitorCheck(Base):
    __tablename__ = "monitor_checks"

    monitor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("price_monitors.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    current_price: Mapped[float] = mapped_column(Float, nullable=False)
    price_change_pct: Mapped[float] = mapped_column(Float, nullable=False)
    alert_triggered: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    fare_data: Mapped[dict | None] = mapped_column(JSONB)
    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    monitor = relationship("PriceMonitor", back_populates="checks")
