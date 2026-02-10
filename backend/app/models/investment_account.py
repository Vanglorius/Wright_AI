from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class AccountType(str, enum.Enum):
    BROKERAGE = "brokerage"
    ROTH_IRA = "roth_ira"
    TRADITIONAL_IRA = "traditional_ira"
    FOUR01K = "401k"
    ROTH_401K = "roth_401k"
    HSA = "hsa"
    FIVE29 = "529"
    OTHER = "other"


class InvestmentAccount(Base):
    __tablename__ = "investment_accounts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    account_type = Column(Enum(AccountType), nullable=False)
    account_label = Column(String(100), nullable=False)
    balance = Column(Float, nullable=False)
    monthly_contribution = Column(Float, default=0.0)
    allocation = Column(JSON, nullable=True)  # {"stocks": 60, "bonds": 30, "cash": 10}

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user = relationship("User", back_populates="investment_accounts")
