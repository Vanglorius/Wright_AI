"""Pydantic request/response schemas for the FareGenie API."""

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator


# ── Auth Schemas ──────────────────────────────────────────────────────────────


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefresh(BaseModel):
    refresh_token: str


# ── User Schemas ──────────────────────────────────────────────────────────────


class UserProfile(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str | None
    subscription_tier: str
    analyses_remaining: int
    email_verified: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class SubscriptionInfo(BaseModel):
    plan: str
    status: str
    analyses_limit: int
    monitors_limit: int
    current_period_start: datetime | None
    current_period_end: datetime | None

    model_config = {"from_attributes": True}


# ── Analysis Schemas ──────────────────────────────────────────────────────────

VALID_CABIN_CLASSES = {"economy", "premium_economy", "business", "first"}


class AnalysisRequest(BaseModel):
    origin_iata: str = Field(min_length=3, max_length=3, description="Origin airport IATA code")
    destination_iata: str = Field(
        min_length=3, max_length=3, description="Destination airport IATA code"
    )
    departure_date: str = Field(description="Departure date (YYYY-MM-DD)")
    return_date: str | None = Field(default=None, description="Return date (YYYY-MM-DD)")
    cabin_class: str = Field(default="economy", description="Cabin class preference")
    passengers: int = Field(default=1, ge=1, le=9, description="Number of passengers")
    flexible_dates: bool = Field(default=False, description="Allow +/- 3 days flexibility")

    @field_validator("origin_iata", "destination_iata")
    @classmethod
    def validate_iata(cls, v: str) -> str:
        return v.upper().strip()

    @field_validator("cabin_class")
    @classmethod
    def validate_cabin_class(cls, v: str) -> str:
        v = v.lower().strip()
        if v not in VALID_CABIN_CLASSES:
            raise ValueError(f"cabin_class must be one of: {VALID_CABIN_CLASSES}")
        return v


class AnalysisJobResponse(BaseModel):
    job_id: uuid.UUID
    status: str
    message: str = "Analysis submitted successfully"


class ModuleResult(BaseModel):
    module_number: int
    module_name: str
    status: str
    result: dict | None = None
    execution_time_ms: int | None = None

    model_config = {"from_attributes": True}


class AnalysisResponse(BaseModel):
    id: uuid.UUID
    status: str
    origin_iata: str
    destination_iata: str
    departure_date: str
    return_date: str | None
    cabin_class: str
    passengers: int
    total_savings_estimate: float | None
    best_price_found: float | None
    baseline_price: float | None
    report_summary: str | None
    modules: list[ModuleResult] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalysisListItem(BaseModel):
    id: uuid.UUID
    status: str
    origin_iata: str
    destination_iata: str
    departure_date: str
    return_date: str | None
    cabin_class: str
    total_savings_estimate: float | None
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Monitor Schemas ───────────────────────────────────────────────────────────


class MonitorCreateRequest(BaseModel):
    analysis_id: uuid.UUID | None = None
    origin_iata: str = Field(min_length=3, max_length=3)
    destination_iata: str = Field(min_length=3, max_length=3)
    departure_date: str
    return_date: str | None = None
    cabin_class: str = "economy"
    baseline_price: float = Field(gt=0)
    alert_threshold_pct: float = Field(default=5.0, ge=1.0, le=50.0)
    alert_threshold_abs: float | None = Field(default=None, ge=1.0)
    notify_email: bool = True
    notify_push: bool = False

    @field_validator("origin_iata", "destination_iata")
    @classmethod
    def validate_iata(cls, v: str) -> str:
        return v.upper().strip()


class MonitorResponse(BaseModel):
    id: uuid.UUID
    origin_iata: str
    destination_iata: str
    departure_date: str
    return_date: str | None
    cabin_class: str
    baseline_price: float
    alert_threshold_pct: float
    alert_threshold_abs: float | None
    status: str
    notify_email: bool
    notify_push: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class MonitorCheckResponse(BaseModel):
    id: uuid.UUID
    current_price: float
    price_change_pct: float
    alert_triggered: bool
    checked_at: datetime

    model_config = {"from_attributes": True}


# ── Pagination ────────────────────────────────────────────────────────────────


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    per_page: int
    pages: int


# ── Health ────────────────────────────────────────────────────────────────────


class HealthResponse(BaseModel):
    status: str
    version: str
    database: str
    redis: str
    services: dict[str, str] = {}
