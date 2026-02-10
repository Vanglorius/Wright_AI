from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# Debt Items
class DebtItemCreate(BaseModel):
    label: str = Field(..., max_length=100)
    debt_type: str
    balance: float = Field(..., gt=0)
    interest_rate: float = Field(..., ge=0, le=100)
    minimum_payment: float = Field(..., ge=0)
    extra_payment: float = Field(0.0, ge=0)


class DebtItemUpdate(BaseModel):
    label: Optional[str] = Field(None, max_length=100)
    debt_type: Optional[str] = None
    balance: Optional[float] = Field(None, gt=0)
    interest_rate: Optional[float] = Field(None, ge=0, le=100)
    minimum_payment: Optional[float] = Field(None, ge=0)
    extra_payment: Optional[float] = Field(None, ge=0)


class DebtItemResponse(BaseModel):
    id: int
    user_id: int
    label: str
    debt_type: str
    balance: float
    interest_rate: float
    minimum_payment: float
    extra_payment: float
    created_at: datetime

    class Config:
        from_attributes = True


# Expense Categories
class ExpenseCategoryCreate(BaseModel):
    category: str = Field(..., max_length=100)
    monthly_amount: float = Field(..., ge=0)
    is_essential: bool = True
    is_subscription: bool = False
    notes: Optional[str] = Field(None, max_length=500)


class ExpenseCategoryUpdate(BaseModel):
    category: Optional[str] = Field(None, max_length=100)
    monthly_amount: Optional[float] = Field(None, ge=0)
    is_essential: Optional[bool] = None
    is_subscription: Optional[bool] = None
    notes: Optional[str] = Field(None, max_length=500)


class ExpenseCategoryResponse(BaseModel):
    id: int
    user_id: int
    category: str
    monthly_amount: float
    is_essential: bool
    is_subscription: bool
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Income Sources
class IncomeSourceCreate(BaseModel):
    source_type: str = Field(..., max_length=100)
    amount: float = Field(..., gt=0)
    frequency: str
    is_w2: bool = True
    is_1099: bool = False
    employer_match_401k: Optional[float] = Field(None, ge=0, le=100)
    has_benefits: bool = False


class IncomeSourceUpdate(BaseModel):
    source_type: Optional[str] = Field(None, max_length=100)
    amount: Optional[float] = Field(None, gt=0)
    frequency: Optional[str] = None
    is_w2: Optional[bool] = None
    is_1099: Optional[bool] = None
    employer_match_401k: Optional[float] = Field(None, ge=0, le=100)
    has_benefits: Optional[bool] = None


class IncomeSourceResponse(BaseModel):
    id: int
    user_id: int
    source_type: str
    amount: float
    frequency: str
    is_w2: bool
    is_1099: bool
    employer_match_401k: Optional[float] = None
    has_benefits: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Investment Accounts
class InvestmentAccountCreate(BaseModel):
    account_type: str
    account_label: str = Field(..., max_length=100)
    balance: float = Field(..., ge=0)
    monthly_contribution: float = Field(0.0, ge=0)
    allocation: Optional[dict] = None


class InvestmentAccountUpdate(BaseModel):
    account_type: Optional[str] = None
    account_label: Optional[str] = Field(None, max_length=100)
    balance: Optional[float] = Field(None, ge=0)
    monthly_contribution: Optional[float] = Field(None, ge=0)
    allocation: Optional[dict] = None


class InvestmentAccountResponse(BaseModel):
    id: int
    user_id: int
    account_type: str
    account_label: str
    balance: float
    monthly_contribution: float
    allocation: Optional[dict] = None
    created_at: datetime

    class Config:
        from_attributes = True
