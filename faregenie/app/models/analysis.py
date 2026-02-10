"""Analysis and AnalysisModule models."""

import uuid

from sqlalchemy import (
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from faregenie.app.models.base import Base


class Analysis(Base):
    __tablename__ = "analyses"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(20), default="pending", server_default="pending", nullable=False, index=True
    )
    origin_iata: Mapped[str] = mapped_column(String(3), nullable=False, index=True)
    destination_iata: Mapped[str] = mapped_column(String(3), nullable=False, index=True)
    departure_date: Mapped[str] = mapped_column(String(10), nullable=False)
    return_date: Mapped[str | None] = mapped_column(String(10))
    cabin_class: Mapped[str] = mapped_column(String(20), default="economy", server_default="economy")
    passengers: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    flexible_dates: Mapped[bool] = mapped_column(default=False, server_default="false")
    total_savings_estimate: Mapped[float | None] = mapped_column(Float)
    best_price_found: Mapped[float | None] = mapped_column(Float)
    baseline_price: Mapped[float | None] = mapped_column(Float)
    report_summary: Mapped[str | None] = mapped_column(Text)
    route_hash: Mapped[str | None] = mapped_column(String(64), index=True)
    error_message: Mapped[str | None] = mapped_column(Text)

    # Relationships
    user = relationship("User", back_populates="analyses")
    modules = relationship(
        "AnalysisModule", back_populates="analysis", lazy="selectin", order_by="AnalysisModule.module_number"
    )
    fare_snapshots = relationship("FareSnapshot", back_populates="analysis", lazy="selectin")
    monitor = relationship("PriceMonitor", back_populates="analysis", uselist=False, lazy="selectin")


class AnalysisModule(Base):
    __tablename__ = "analysis_modules"

    analysis_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("analyses.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    module_number: Mapped[int] = mapped_column(Integer, nullable=False)
    module_name: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), default="pending", server_default="pending", nullable=False
    )
    result_json: Mapped[dict | None] = mapped_column(JSONB)
    token_usage_input: Mapped[int | None] = mapped_column(Integer)
    token_usage_output: Mapped[int | None] = mapped_column(Integer)
    execution_time_ms: Mapped[int | None] = mapped_column(Integer)
    error_message: Mapped[str | None] = mapped_column(Text)

    # Relationships
    analysis = relationship("Analysis", back_populates="modules")
