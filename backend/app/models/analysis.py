from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, JSON, Enum, Text
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class ModuleType(str, enum.Enum):
    PERSONAL_FINANCE_AUDIT = "personal_finance_audit"
    INVESTMENT_PORTFOLIO = "investment_portfolio"
    DEBT_AVALANCHE = "debt_avalanche"
    HIDDEN_MONEY = "hidden_money"
    TAX_STRATEGY = "tax_strategy"
    EMERGENCY_FUND = "emergency_fund"
    RETIREMENT_ROADMAP = "retirement_roadmap"


class AnalysisStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


MODULE_INFO = {
    ModuleType.PERSONAL_FINANCE_AUDIT: {
        "id": 1,
        "name": "Personal Finance Audit",
        "description": "Analyze overall financial health from income, expenses, debt, and savings",
    },
    ModuleType.INVESTMENT_PORTFOLIO: {
        "id": 2,
        "name": "Investment Portfolio Builder",
        "description": "Build diversified portfolio based on risk tolerance, timeline, and capital",
    },
    ModuleType.DEBT_AVALANCHE: {
        "id": 3,
        "name": "Debt Avalanche Optimizer",
        "description": "Calculate mathematically optimal debt payoff strategy",
    },
    ModuleType.HIDDEN_MONEY: {
        "id": 4,
        "name": "Hidden Money Finder",
        "description": "Identify spending leaks, unnecessary subscriptions, and overspending",
    },
    ModuleType.TAX_STRATEGY: {
        "id": 5,
        "name": "Tax Strategy Maximizer",
        "description": "Find missed deductions, credits, and tax-advantaged account strategies",
    },
    ModuleType.EMERGENCY_FUND: {
        "id": 6,
        "name": "Emergency Fund Calculator",
        "description": "Calculate ideal emergency fund and plan to build it",
    },
    ModuleType.RETIREMENT_ROADMAP: {
        "id": 7,
        "name": "Early Retirement Roadmap",
        "description": "Project retirement timeline and identify acceleration strategies",
    },
}


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    module_type = Column(Enum(ModuleType), nullable=False)
    prompt_version = Column(String(20), default="1.0")
    input_data = Column(JSON, nullable=True)
    status = Column(Enum(AnalysisStatus), default=AnalysisStatus.PENDING, nullable=False)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="analysis_runs")
    result = relationship("AnalysisResult", back_populates="analysis_run", uselist=False, cascade="all, delete-orphan")


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("analysis_runs.id", ondelete="CASCADE"), unique=True, nullable=False)
    module_type = Column(Enum(ModuleType), nullable=False)
    health_score = Column(Float, nullable=True)  # 0-100
    result_data = Column(JSON, nullable=False)
    recommendations = Column(JSON, nullable=True)
    summary = Column(Text, nullable=True)
    confidence = Column(Float, nullable=True)  # 0-1

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    analysis_run = relationship("AnalysisRun", back_populates="result")


class AnalysisHistory(Base):
    __tablename__ = "analysis_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Float, nullable=False)
    module_type = Column(Enum(ModuleType), nullable=True)
    recorded_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
