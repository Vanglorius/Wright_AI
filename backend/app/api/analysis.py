"""Analysis job API routes."""

import json
import logging
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.api.auth import get_current_user_dep
from app.models.analysis import (
    AnalysisJob,
    AnalysisJobCreate,
    AnalysisJobResponse,
    AnalysisReport,
    AnalysisReportResponse,
)
from app.models.user import User
from app.services.cache import cache_get, channel_data_key, report_key
from app.services.stripe_service import get_analysis_limit

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/analysis", tags=["analysis"])
settings = get_settings()


@router.post("/jobs", response_model=AnalysisJobResponse)
async def create_analysis_job(
    body: AnalysisJobCreate,
    user: User = Depends(get_current_user_dep),
    db: AsyncSession = Depends(get_db),
):
    """Create a new analysis job. Dispatched to background worker queue."""
    # Check if user has YouTube connected
    if not user.youtube_channel_id:
        raise HTTPException(
            status_code=400,
            detail="Please connect your YouTube account first",
        )

    # Check analysis quota
    limit = get_analysis_limit(user.subscription_tier)
    current_count = int(user.analyses_this_month or "0")
    if current_count >= limit:
        raise HTTPException(
            status_code=429,
            detail=f"Monthly analysis limit reached ({limit}). Upgrade your plan for more analyses.",
        )

    # Check for cached channel data
    cached_data = await cache_get(channel_data_key(user.youtube_channel_id))

    # Create the job
    job = AnalysisJob(
        user_id=user.id,
        status="pending",
        channel_data=cached_data,  # May be None; worker will fetch if needed
    )
    db.add(job)

    # Increment analysis count
    await db.execute(
        text("UPDATE users SET analyses_this_month = :count WHERE id = :id"),
        {"count": str(current_count + 1), "id": str(user.id)},
    )

    await db.flush()

    logger.info(f"Created analysis job {job.id} for user {user.id}")
    return AnalysisJobResponse.model_validate(job)


@router.get("/jobs", response_model=list[AnalysisJobResponse])
async def list_analysis_jobs(
    status: Optional[str] = None,
    limit: int = 20,
    user: User = Depends(get_current_user_dep),
    db: AsyncSession = Depends(get_db),
):
    """List the user's analysis jobs."""
    query = select(AnalysisJob).where(AnalysisJob.user_id == user.id)
    if status:
        query = query.where(AnalysisJob.status == status)
    query = query.order_by(AnalysisJob.created_at.desc()).limit(limit)

    result = await db.execute(query)
    jobs = result.scalars().all()
    return [AnalysisJobResponse.model_validate(j) for j in jobs]


@router.get("/jobs/{job_id}", response_model=AnalysisJobResponse)
async def get_analysis_job(
    job_id: UUID,
    user: User = Depends(get_current_user_dep),
    db: AsyncSession = Depends(get_db),
):
    """Get the status of a specific analysis job."""
    result = await db.execute(
        select(AnalysisJob).where(
            AnalysisJob.id == job_id,
            AnalysisJob.user_id == user.id,
        )
    )
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Analysis job not found")
    return AnalysisJobResponse.model_validate(job)


@router.get("/jobs/{job_id}/report")
async def get_analysis_report(
    job_id: UUID,
    user: User = Depends(get_current_user_dep),
    db: AsyncSession = Depends(get_db),
):
    """Get the full analysis report for a completed job."""
    # Try cache first
    cached = await cache_get(report_key(str(job_id)))
    if cached:
        return cached

    # Fall back to database
    result = await db.execute(
        select(AnalysisReport).where(
            AnalysisReport.job_id == job_id,
            AnalysisReport.user_id == user.id,
        )
    )
    report = result.scalar_one_or_none()
    if not report:
        # Check if job exists and is still running
        job_result = await db.execute(
            select(AnalysisJob).where(
                AnalysisJob.id == job_id,
                AnalysisJob.user_id == user.id,
            )
        )
        job = job_result.scalar_one_or_none()
        if not job:
            raise HTTPException(status_code=404, detail="Analysis job not found")
        if job.status == "pending" or job.status == "running":
            raise HTTPException(
                status_code=202,
                detail=f"Analysis is still {job.status}. Current module: {job.current_module}",
            )
        if job.status == "failed":
            raise HTTPException(
                status_code=500,
                detail=f"Analysis failed: {job.error_message}",
            )

    return report.report_data


@router.get("/reports", response_model=list[AnalysisReportResponse])
async def list_reports(
    limit: int = 10,
    user: User = Depends(get_current_user_dep),
    db: AsyncSession = Depends(get_db),
):
    """List the user's analysis reports (most recent first)."""
    result = await db.execute(
        select(AnalysisReport)
        .where(AnalysisReport.user_id == user.id)
        .order_by(AnalysisReport.created_at.desc())
        .limit(limit)
    )
    reports = result.scalars().all()
    return [AnalysisReportResponse.model_validate(r) for r in reports]
