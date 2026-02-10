from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel


class AnalysisRequest(BaseModel):
    """Request to trigger an AI analysis for a specific module."""
    module_type: str
    additional_context: Optional[str] = None


class AnalysisRunResponse(BaseModel):
    id: int
    user_id: int
    module_type: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class AnalysisResultResponse(BaseModel):
    id: int
    run_id: int
    module_type: str
    health_score: Optional[float] = None
    result_data: dict
    recommendations: Optional[list] = None
    summary: Optional[str] = None
    confidence: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisFullResponse(BaseModel):
    """Combined run + result response."""
    run: AnalysisRunResponse
    result: Optional[AnalysisResultResponse] = None


class DashboardResponse(BaseModel):
    overall_health_score: Optional[float] = None
    module_scores: dict[str, Optional[float]]
    recent_analyses: list[AnalysisRunResponse]
    top_recommendations: list[dict]
    financial_snapshot: dict


class AnalysisHistoryEntry(BaseModel):
    metric_name: str
    metric_value: float
    module_type: Optional[str] = None
    recorded_at: datetime

    class Config:
        from_attributes = True


class ModuleInfo(BaseModel):
    id: int
    module_type: str
    name: str
    description: str
    is_available: bool  # based on subscription tier
    last_analysis: Optional[datetime] = None
