"""Background worker for processing analysis jobs.

Uses PostgreSQL FOR UPDATE SKIP LOCKED pattern for reliable job processing.
"""

import asyncio
import json
import logging

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import async_session
from app.services.cache import cache_set, report_key
from app.services.claude_client import ClaudeClient
from app.services.orchestrator import AnalysisPipeline
from app.services.youtube_analytics import YouTubeDataFetcher
from app.services.youtube_auth import build_credentials_from_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

POLL_INTERVAL = 5  # seconds between job queue polls


async def pick_next_job(db: AsyncSession) -> dict | None:
    """Pick the next pending job using FOR UPDATE SKIP LOCKED."""
    result = await db.execute(
        text("""
            UPDATE analysis_jobs
            SET status = 'running', started_at = NOW()
            WHERE id = (
                SELECT id FROM analysis_jobs
                WHERE status = 'pending'
                ORDER BY created_at ASC
                LIMIT 1
                FOR UPDATE SKIP LOCKED
            )
            RETURNING id, user_id, channel_data
        """)
    )
    row = result.fetchone()
    await db.commit()
    if row:
        return {"id": str(row[0]), "user_id": str(row[1]), "channel_data": row[2]}
    return None


async def fetch_channel_data_for_job(db: AsyncSession, user_id: str) -> dict:
    """Fetch YouTube channel data for a user's analysis job."""
    result = await db.execute(
        text(
            "SELECT youtube_channel_id, access_token_encrypted, refresh_token_encrypted "
            "FROM users WHERE id = :user_id"
        ),
        {"user_id": user_id},
    )
    row = result.fetchone()
    if not row or not row[0]:
        raise ValueError("User has no connected YouTube channel")

    channel_id, access_enc, refresh_enc = row
    credentials = build_credentials_from_db(access_enc, refresh_enc)
    fetcher = YouTubeDataFetcher(credentials)
    return await fetcher.fetch_all_channel_data(channel_id)


async def process_job(job: dict):
    """Process a single analysis job."""
    job_id = job["id"]
    user_id = job["user_id"]
    logger.info(f"Processing job {job_id} for user {user_id}")

    async with async_session() as db:
        try:
            # Use cached channel data from job if available, otherwise fetch
            channel_data = job.get("channel_data")
            if not channel_data:
                channel_data = await fetch_channel_data_for_job(db, user_id)
                # Store channel data on the job for potential retries
                await db.execute(
                    text("UPDATE analysis_jobs SET channel_data = :data WHERE id = :id"),
                    {"data": json.dumps(channel_data, default=str), "id": job_id},
                )
                await db.commit()

            # Run the analysis pipeline
            claude = ClaudeClient()
            pipeline = AnalysisPipeline(channel_data, claude, db, job_id)
            report_data = await pipeline.run()

            # Store the report
            await db.execute(
                text("""
                    INSERT INTO analysis_reports (user_id, job_id, report_data)
                    VALUES (:user_id, :job_id, :report_data)
                """),
                {
                    "user_id": user_id,
                    "job_id": job_id,
                    "report_data": json.dumps(report_data, default=str),
                },
            )

            # Update job with final results
            await db.execute(
                text("""
                    UPDATE analysis_jobs
                    SET module_results = :results, status = 'complete', completed_at = NOW()
                    WHERE id = :id
                """),
                {"results": json.dumps(report_data, default=str), "id": job_id},
            )
            await db.commit()

            # Cache the report for fast retrieval
            await cache_set(report_key(job_id), report_data, ttl_seconds=604800)

            logger.info(f"Job {job_id} completed successfully")

        except Exception as e:
            logger.error(f"Job {job_id} failed: {e}")
            await db.execute(
                text(
                    "UPDATE analysis_jobs SET status = 'failed', error_message = :error WHERE id = :id"
                ),
                {"error": str(e), "id": job_id},
            )
            await db.commit()


async def worker_loop():
    """Main worker loop: poll for jobs and process them."""
    logger.info("CreatorPulse background worker started")
    while True:
        try:
            async with async_session() as db:
                job = await pick_next_job(db)

            if job:
                await process_job(job)
            else:
                await asyncio.sleep(POLL_INTERVAL)

        except Exception as e:
            logger.error(f"Worker loop error: {e}")
            await asyncio.sleep(POLL_INTERVAL)


def run_worker():
    """Entry point for the background worker."""
    asyncio.run(worker_loop())


if __name__ == "__main__":
    run_worker()
