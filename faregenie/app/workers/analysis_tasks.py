"""Celery tasks for analysis pipeline execution."""

import asyncio
import logging
import uuid

from faregenie.app.workers import celery_app

logger = logging.getLogger(__name__)


def _run_async(coro):
    """Run an async coroutine in a synchronous Celery task."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(
    name="faregenie.run_full_analysis",
    bind=True,
    max_retries=1,
    default_retry_delay=30,
)
def run_full_analysis(self, analysis_id: str) -> dict:
    """Execute the full 7-module analysis pipeline.

    This is dispatched when a user submits a new analysis request.
    The orchestrator handles the sequential module execution.
    """
    logger.info(f"Starting full analysis: {analysis_id}")

    async def _execute():
        from faregenie.app.db import async_session
        from faregenie.app.engine.orchestrator import AnalysisOrchestrator

        async with async_session() as db:
            orchestrator = AnalysisOrchestrator(db)
            await orchestrator.run_full_analysis(uuid.UUID(analysis_id))

    try:
        _run_async(_execute())
        return {"status": "complete", "analysis_id": analysis_id}
    except Exception as exc:
        logger.error(f"Analysis {analysis_id} failed: {exc}")
        # Mark as failed in database
        async def _mark_failed():
            from faregenie.app.db import async_session
            from faregenie.app.models.analysis import Analysis

            async with async_session() as db:
                analysis = await db.get(Analysis, uuid.UUID(analysis_id))
                if analysis:
                    analysis.status = "failed"
                    analysis.error_message = str(exc)
                    await db.commit()

        _run_async(_mark_failed())
        raise self.retry(exc=exc)


@celery_app.task(
    name="faregenie.run_single_module",
    bind=True,
    max_retries=2,
    default_retry_delay=15,
)
def run_single_module(self, analysis_id: str, module_number: int) -> dict:
    """Re-run a single analysis module (for retries)."""
    logger.info(f"Re-running module {module_number} for analysis {analysis_id}")

    async def _execute():
        from faregenie.app.db import async_session
        from faregenie.app.engine.orchestrator import AnalysisOrchestrator

        async with async_session() as db:
            orchestrator = AnalysisOrchestrator(db)
            result = await orchestrator.run_single_module(
                uuid.UUID(analysis_id), module_number
            )
            return result

    try:
        result = _run_async(_execute())
        status = result.status if result else "not_found"
        return {
            "status": status,
            "analysis_id": analysis_id,
            "module_number": module_number,
        }
    except Exception as exc:
        logger.error(f"Module {module_number} retry failed: {exc}")
        raise self.retry(exc=exc)
