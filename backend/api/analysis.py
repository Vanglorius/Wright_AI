import asyncio
import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from database import get_db, async_session
from models.database import User, Resume, AnalysisJob
from models.schemas import (
    AnalysisJobResponse,
    AnalysisReportResponse,
    ResumeResponse,
)
from services.auth import get_current_user
from services.resume_parser import ResumeParser
from services.job_scraper import JobPostingScraper
from services.orchestrator import ApplicationAnalysisPipeline

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter(prefix="/api/analysis", tags=["analysis"])


# ─── Resume Upload ────────────────────────────────────────────────────────────

@router.post("/upload-resume", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    name: str = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Validate file type
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in settings.ALLOWED_RESUME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(settings.ALLOWED_RESUME_TYPES)}",
        )

    # Read and validate file size
    file_bytes = await file.read()
    if len(file_bytes) > settings.MAX_RESUME_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {settings.MAX_RESUME_SIZE_MB}MB",
        )

    # Parse resume text
    try:
        raw_text = ResumeParser.parse(file_bytes, file.filename)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Check for duplicate
    file_hash = ResumeParser.compute_hash(file_bytes)
    result = await db.execute(
        select(Resume).where(
            Resume.user_id == current_user.id,
            Resume.file_hash == file_hash,
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        return existing

    # Save resume
    resume = Resume(
        user_id=current_user.id,
        name=name or file.filename,
        raw_text=raw_text,
        file_hash=file_hash,
        original_filename=file.filename,
    )
    db.add(resume)
    await db.commit()
    await db.refresh(resume)
    return resume


@router.get("/resumes", response_model=list[ResumeResponse])
async def list_resumes(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Resume)
        .where(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
    )
    return result.scalars().all()


# ─── Analysis Pipeline ────────────────────────────────────────────────────────

async def run_analysis_pipeline(job_id: str, resume_text: str, job_posting: dict, full_pipeline: bool):
    """Background task to run the AI analysis pipeline."""
    async with async_session() as db:
        result = await db.execute(select(AnalysisJob).where(AnalysisJob.id == job_id))
        job = result.scalar_one_or_none()
        if not job:
            logger.error(f"Analysis job {job_id} not found")
            return

        try:
            pipeline = ApplicationAnalysisPipeline(
                resume_text=resume_text,
                job_posting=job_posting,
                job=job,
                db=db,
                full_pipeline=full_pipeline,
            )
            await pipeline.run()
        except Exception as e:
            logger.error(f"Pipeline failed for job {job_id}: {str(e)}")
            job.status = "failed"
            job.error_message = str(e)
            await db.commit()


@router.post("/start", response_model=AnalysisJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def start_analysis(
    background_tasks: BackgroundTasks,
    resume_id: UUID = Form(...),
    job_posting_text: str = Form(None),
    job_posting_url: str = Form(None),
    company_name: str = Form(None),
    job_title: str = Form(None),
    full_pipeline: bool = Form(True),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Validate inputs
    if not job_posting_text and not job_posting_url:
        raise HTTPException(
            status_code=400,
            detail="Provide either job_posting_text or job_posting_url",
        )

    # Check usage limits
    tier = current_user.subscription_tier
    limits = {
        "free": settings.FREE_TIER_MONTHLY_LIMIT,
        "starter": settings.STARTER_TIER_MONTHLY_LIMIT,
        "pro": settings.PRO_TIER_MONTHLY_LIMIT,
        "coach": 999,
    }
    if current_user.analyses_used_this_month >= limits.get(tier, 2):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Monthly analysis limit reached for {tier} tier. Upgrade for more analyses.",
        )

    # Get resume
    result = await db.execute(
        select(Resume).where(
            Resume.id == resume_id,
            Resume.user_id == current_user.id,
        )
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    # Extract job posting content
    job_posting = {}
    if job_posting_url and not job_posting_text:
        scraper = JobPostingScraper()
        job_posting = await scraper.extract_from_url(job_posting_url)
        if job_posting.get("error"):
            raise HTTPException(
                status_code=400,
                detail=f"Could not extract job posting from URL. Please paste the text directly. Error: {job_posting['error']}",
            )
    else:
        scraper = JobPostingScraper()
        job_posting = scraper.parse_pasted_text(job_posting_text)

    if company_name:
        job_posting["company"] = company_name
    if job_title:
        job_posting["title"] = job_title

    # Create analysis job
    job = AnalysisJob(
        user_id=current_user.id,
        resume_id=resume.id,
        job_posting_text=job_posting.get("raw_text", job_posting_text or ""),
        job_posting_url=job_posting_url,
        company_name=job_posting.get("company", company_name),
        job_title=job_posting.get("title", job_title),
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)

    # Increment usage counter
    current_user.analyses_used_this_month += 1
    await db.commit()

    # Launch background pipeline
    background_tasks.add_task(
        run_analysis_pipeline,
        str(job.id),
        resume.raw_text,
        job_posting,
        full_pipeline,
    )

    return job


@router.get("/jobs", response_model=list[AnalysisJobResponse])
async def list_jobs(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AnalysisJob)
        .where(AnalysisJob.user_id == current_user.id)
        .order_by(AnalysisJob.created_at.desc())
    )
    return result.scalars().all()


@router.get("/jobs/{job_id}", response_model=AnalysisJobResponse)
async def get_job_status(
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AnalysisJob).where(
            AnalysisJob.id == job_id,
            AnalysisJob.user_id == current_user.id,
        )
    )
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Analysis job not found")
    return job


@router.get("/report/{job_id}", response_model=AnalysisReportResponse)
async def get_report(
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AnalysisJob).where(
            AnalysisJob.id == job_id,
            AnalysisJob.user_id == current_user.id,
        )
    )
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Analysis job not found")
    if job.status != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Analysis is still {job.status}. Check back when completed.",
        )
    return job
