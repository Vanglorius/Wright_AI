"""Dashboard and cross-module intelligence endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.analysis import DashboardResponse, AnalysisRunResponse, AnalysisHistoryEntry
from app.services.analysis_service import analysis_service

router = APIRouter(tags=["Dashboard"])


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get aggregated financial health dashboard with cross-module insights."""
    data = await analysis_service.get_dashboard_data(db, user.id)

    return DashboardResponse(
        overall_health_score=data["overall_health_score"],
        module_scores=data["module_scores"],
        recent_analyses=[
            AnalysisRunResponse(
                id=r.id,
                user_id=r.user_id,
                module_type=r.module_type.value,
                status=r.status.value,
                created_at=r.created_at,
                completed_at=r.completed_at,
                error_message=r.error_message,
            )
            for r in data["recent_analyses"]
        ],
        top_recommendations=data["top_recommendations"],
        financial_snapshot=data["financial_snapshot"],
    )


@router.get("/history", response_model=list[AnalysisHistoryEntry])
async def get_analysis_history(
    module_type: str = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get historical trend data for financial metrics."""
    entries = await analysis_service.get_analysis_history(db, user.id, module_type)
    return [
        AnalysisHistoryEntry(
            metric_name=e.metric_name,
            metric_value=e.metric_value,
            module_type=e.module_type.value if e.module_type else None,
            recorded_at=e.recorded_at,
        )
        for e in entries
    ]
