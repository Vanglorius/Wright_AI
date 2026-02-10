from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.core.database import Base


class FinancialProfile(Base):
    __tablename__ = "financial_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)

    # Core financial data
    monthly_income = Column(Float, nullable=True)
    monthly_expenses = Column(Float, nullable=True)
    monthly_expenses_breakdown = Column(JSON, nullable=True)  # {"housing": 1500, "food": 600, ...}
    total_debt = Column(Float, nullable=True)
    total_savings = Column(Float, nullable=True)
    total_investments = Column(Float, nullable=True)

    # Personal info for analysis
    age = Column(Integer, nullable=True)
    dependents = Column(Integer, default=0)
    filing_status = Column(String(50), nullable=True)  # single, married_jointly, married_separately, head_of_household
    state_of_residence = Column(String(2), nullable=True)
    employment_type = Column(String(50), nullable=True)  # w2, self_employed, mixed, retired

    # Goals
    target_retirement_age = Column(Integer, nullable=True)
    financial_goals = Column(JSON, nullable=True)  # ["buy_home", "pay_off_debt", "retire_early"]
    risk_tolerance = Column(String(20), nullable=True)  # conservative, moderate, aggressive

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    user = relationship("User", back_populates="financial_profile")
