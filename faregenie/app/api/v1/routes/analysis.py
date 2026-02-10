"""Analysis routes: submit, poll, retrieve results."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from faregenie.app.api.v1.dependencies import get_current_user, require_analyses_remaining
from faregenie.app.api.v1.schemas import (
    AnalysisJobResponse,
    AnalysisListItem,
    AnalysisRequest,
    AnalysisResponse,
    ModuleResult,
)
from faregenie.app.config import settings
from faregenie.app.db import get_db
from faregenie.app.models.analysis import Analysis, AnalysisModule
from faregenie.app.models.user import User
from faregenie.app.services.amadeus_client import AmadeusClient

router = APIRouter(prefix="/analysis", tags=["Analysis"])


@router.post("", response_model=AnalysisJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def submit_analysis(
    body: AnalysisRequest,
    current_user: User = Depends(require_analyses_remaining),
    db: AsyncSession = Depends(get_db),
):
    """Submit a new flight analysis.

    Returns a job_id for async polling. The analysis runs in the background
    through the 7-module pipeline.
    """
    # Compute route hash for cache lookup
    route_hash = AmadeusClient.compute_route_hash(
        body.origin_iata,
        body.destination_iata,
        body.departure_date,
        body.return_date,
        body.cabin_class,
        body.passengers,
    )

    # Check for cached recent analysis
    result = await db.execute(
        select(Analysis)
        .where(Analysis.route_hash == route_hash)
        .where(Analysis.status == "complete")
        .order_by(Analysis.created_at.desc())
        .limit(1)
    )
    cached = result.scalar_one_or_none()
    if cached:
        # Return cached analysis within TTL
        from datetime import datetime, timedelta, timezone

        cache_age = datetime.now(tz=timezone.utc) - cached.created_at.replace(
            tzinfo=timezone.utc
        )
        if cache_age < timedelta(seconds=settings.cache_ttl_analysis):
            return AnalysisJobResponse(
                job_id=cached.id,
                status="complete",
                message="Returning cached analysis (within 4-hour window)",
            )

    # Create new analysis record
    analysis = Analysis(
        user_id=current_user.id,
        origin_iata=body.origin_iata,
        destination_iata=body.destination_iata,
        departure_date=body.departure_date,
        return_date=body.return_date,
        cabin_class=body.cabin_class,
        passengers=body.passengers,
        flexible_dates=body.flexible_dates,
        route_hash=route_hash,
        status="pending",
    )
    db.add(analysis)
    await db.flush()
    await db.refresh(analysis)

    # Decrement remaining analyses
    current_user.analyses_remaining -= 1
    await db.flush()

    # Dispatch to Celery worker
    from faregenie.app.workers.analysis_tasks import run_full_analysis

    run_full_analysis.delay(str(analysis.id))

    return AnalysisJobResponse(
        job_id=analysis.id,
        status="pending",
        message="Analysis submitted. Poll GET /analysis/{job_id} for results.",
    )


@router.get("/{job_id}", response_model=AnalysisResponse)
async def get_analysis(
    job_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get analysis status and results.

    Returns partial results while processing — completed modules
    are included even while others are still running.
    """
    analysis = await db.get(Analysis, job_id)
    if not analysis or analysis.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")

    modules = []
    for mod in analysis.modules:
        modules.append(
            ModuleResult(
                module_number=mod.module_number,
                module_name=mod.module_name,
                status=mod.status,
                result=mod.result_json,
                execution_time_ms=mod.execution_time_ms,
            )
        )

    return AnalysisResponse(
        id=analysis.id,
        status=analysis.status,
        origin_iata=analysis.origin_iata,
        destination_iata=analysis.destination_iata,
        departure_date=analysis.departure_date,
        return_date=analysis.return_date,
        cabin_class=analysis.cabin_class,
        passengers=analysis.passengers,
        total_savings_estimate=analysis.total_savings_estimate,
        best_price_found=analysis.best_price_found,
        baseline_price=analysis.baseline_price,
        report_summary=analysis.report_summary,
        modules=modules,
        created_at=analysis.created_at,
    )


@router.get("/{job_id}/module/{module_number}", response_model=ModuleResult)
async def get_module_result(
    job_id: uuid.UUID,
    module_number: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific module's result (for progressive loading)."""
    analysis = await db.get(Analysis, job_id)
    if not analysis or analysis.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")

    for mod in analysis.modules:
        if mod.module_number == module_number:
            return ModuleResult(
                module_number=mod.module_number,
                module_name=mod.module_name,
                status=mod.status,
                result=mod.result_json,
                execution_time_ms=mod.execution_time_ms,
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Module {module_number} not found or not yet processed",
    )


@router.get("", response_model=list[AnalysisListItem])
async def list_analyses(
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List the current user's analysis history with pagination."""
    offset = (page - 1) * per_page
    result = await db.execute(
        select(Analysis)
        .where(Analysis.user_id == current_user.id)
        .order_by(Analysis.created_at.desc())
        .offset(offset)
        .limit(per_page)
    )
    analyses = result.scalars().all()
    return [
        AnalysisListItem(
            id=a.id,
            status=a.status,
            origin_iata=a.origin_iata,
            destination_iata=a.destination_iata,
            departure_date=a.departure_date,
            return_date=a.return_date,
            cabin_class=a.cabin_class,
            total_savings_estimate=a.total_savings_estimate,
            created_at=a.created_at,
        )
        for a in analyses
    ]
