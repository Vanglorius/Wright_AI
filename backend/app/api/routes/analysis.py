"""Routes for triggering AI analysis and retrieving results for all 7 modules."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from datetime import datetime, timezone, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, SubscriptionTier
from app.models.analysis import (
    AnalysisRun, AnalysisResult, AnalysisHistory,
    ModuleType, AnalysisStatus, MODULE_INFO,
)
from app.schemas.analysis import (
    AnalysisRequest, AnalysisRunResponse, AnalysisResultResponse,
    AnalysisFullResponse, AnalysisHistoryEntry, ModuleInfo,
)
from app.services.analysis_service import analysis_service

router = APIRouter(prefix="/modules", tags=["Analysis Modules"])


FREE_TIER_MODULE_LIMIT = 1  # 1 analysis per month for free users


async def _check_rate_limit(db: AsyncSession, user: User):
    """Enforce analysis rate limits based on subscription tier."""
    if user.subscription_tier in (SubscriptionTier.PREMIUM, SubscriptionTier.PRO, SubscriptionTier.ADVISOR):
        return  # No limit for paid users (within reason)

    # Count analyses this month for free users
    month_start = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    result = await db.execute(
        select(func.count(AnalysisRun.id)).where(
            AnalysisRun.user_id == user.id,
            AnalysisRun.created_at >= month_start,
            AnalysisRun.status == AnalysisStatus.COMPLETED,
        )
    )
    count = result.scalar()
    if count >= FREE_TIER_MODULE_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Free tier limit reached. Upgrade to Premium for unlimited analyses.",
        )


@router.get("/", response_model=list[ModuleInfo])
async def list_modules(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all 7 analysis modules with availability and last run info."""
    modules = []
    is_paid = user.subscription_tier in (
        SubscriptionTier.PREMIUM, SubscriptionTier.PRO, SubscriptionTier.ADVISOR
    )

    for module_type, info in MODULE_INFO.items():
        # Get last analysis date
        last_run = await db.execute(
            select(AnalysisRun.created_at)
            .where(
                AnalysisRun.user_id == user.id,
                AnalysisRun.module_type == module_type,
                AnalysisRun.status == AnalysisStatus.COMPLETED,
            )
            .order_by(desc(AnalysisRun.created_at))
            .limit(1)
        )
        last_date = last_run.scalar_one_or_none()

        modules.append(ModuleInfo(
            id=info["id"],
            module_type=module_type.value,
            name=info["name"],
            description=info["description"],
            is_available=is_paid or True,  # Free users can try 1/month
            last_analysis=last_date,
        ))

    return modules


@router.post("/{module_type}/analyze", response_model=AnalysisFullResponse)
async def run_module_analysis(
    module_type: str,
    request: AnalysisRequest = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Trigger an AI analysis for a specific module."""
    # Validate module type
    try:
        ModuleType(module_type)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid module type '{module_type}'. Valid types: {[m.value for m in ModuleType]}",
        )

    await _check_rate_limit(db, user)

    additional_context = request.additional_context if request else None
    run = await analysis_service.run_analysis(db, user, module_type, additional_context)

    # Load the result if completed
    result = None
    if run.status == AnalysisStatus.COMPLETED:
        result_row = await db.execute(
            select(AnalysisResult).where(AnalysisResult.run_id == run.id)
        )
        ar = result_row.scalar_one_or_none()
        if ar:
            result = AnalysisResultResponse(
                id=ar.id,
                run_id=ar.run_id,
                module_type=ar.module_type.value,
                health_score=ar.health_score,
                result_data=ar.result_data,
                recommendations=ar.recommendations,
                summary=ar.summary,
                confidence=ar.confidence,
                created_at=ar.created_at,
            )

    run_response = AnalysisRunResponse(
        id=run.id,
        user_id=run.user_id,
        module_type=run.module_type.value,
        status=run.status.value,
        created_at=run.created_at,
        completed_at=run.completed_at,
        error_message=run.error_message,
    )

    return AnalysisFullResponse(run=run_response, result=result)


@router.get("/{module_type}/results", response_model=AnalysisResultResponse)
async def get_module_results(
    module_type: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get the latest analysis results for a specific module."""
    try:
        ModuleType(module_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid module type: {module_type}")

    result = await analysis_service.get_latest_result(db, user.id, module_type)
    if not result:
        raise HTTPException(status_code=404, detail="No analysis results found for this module")

    return AnalysisResultResponse(
        id=result.id,
        run_id=result.run_id,
        module_type=result.module_type.value,
        health_score=result.health_score,
        result_data=result.result_data,
        recommendations=result.recommendations,
        summary=result.summary,
        confidence=result.confidence,
        created_at=result.created_at,
    )


@router.get("/{module_type}/history", response_model=list[AnalysisRunResponse])
async def get_module_history(
    module_type: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get analysis run history for a specific module."""
    try:
        ModuleType(module_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid module type: {module_type}")

    result = await db.execute(
        select(AnalysisRun)
        .where(
            AnalysisRun.user_id == user.id,
            AnalysisRun.module_type == ModuleType(module_type),
        )
        .order_by(desc(AnalysisRun.created_at))
        .limit(20)
    )
    runs = result.scalars().all()

    return [
        AnalysisRunResponse(
            id=r.id,
            user_id=r.user_id,
            module_type=r.module_type.value,
            status=r.status.value,
            created_at=r.created_at,
            completed_at=r.completed_at,
            error_message=r.error_message,
        )
        for r in runs
    ]
