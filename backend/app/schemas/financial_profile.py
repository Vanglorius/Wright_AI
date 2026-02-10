from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class FinancialProfileCreate(BaseModel):
    monthly_income: Optional[float] = Field(None, ge=0)
    monthly_expenses: Optional[float] = Field(None, ge=0)
    monthly_expenses_breakdown: Optional[dict] = None
    total_debt: Optional[float] = Field(None, ge=0)
    total_savings: Optional[float] = Field(None, ge=0)
    total_investments: Optional[float] = Field(None, ge=0)
    age: Optional[int] = Field(None, ge=18, le=120)
    dependents: int = Field(0, ge=0)
    filing_status: Optional[str] = None
    state_of_residence: Optional[str] = Field(None, max_length=2)
    employment_type: Optional[str] = None
    target_retirement_age: Optional[int] = Field(None, ge=30, le=100)
    financial_goals: Optional[list[str]] = None
    risk_tolerance: Optional[str] = None


class FinancialProfileUpdate(FinancialProfileCreate):
    pass


class FinancialProfileResponse(BaseModel):
    id: int
    user_id: int
    monthly_income: Optional[float] = None
    monthly_expenses: Optional[float] = None
    monthly_expenses_breakdown: Optional[dict] = None
    total_debt: Optional[float] = None
    total_savings: Optional[float] = None
    total_investments: Optional[float] = None
    age: Optional[int] = None
    dependents: int = 0
    filing_status: Optional[str] = None
    state_of_residence: Optional[str] = None
    employment_type: Optional[str] = None
    target_retirement_age: Optional[int] = None
    financial_goals: Optional[list[str]] = None
    risk_tolerance: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
