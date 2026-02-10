"""Pipeline orchestration engine for the 7-module analysis pipeline.

MVP runs modules 1, 2, 3, and 7 sequentially with context threading.
"""

import logging
from datetime import datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.content_dna import ContentDNAModule
from app.modules.growth_projection import GrowthProjectionModule
from app.modules.revenue_intel import RevenueIntelModule
from app.modules.sponsorship import SponsorshipModule
from app.services.claude_client import ClaudeClient

logger = logging.getLogger(__name__)

# MVP modules (Phase 1): 1, 2, 3, 7
MVP_MODULES = [
    ("content_dna", ContentDNAModule),
    ("revenue_intel", RevenueIntelModule),
    ("sponsorship", SponsorshipModule),
    ("growth_projection", GrowthProjectionModule),
]


class AnalysisPipeline:
    """Orchestrates the sequential execution of analysis modules."""

    def __init__(
        self,
        channel_data: dict[str, Any],
        claude_client: ClaudeClient,
        db: AsyncSession,
        job_id: str,
    ):
        self.channel_data = channel_data
        self.claude = claude_client
        self.db = db
        self.job_id = job_id
        self.context: dict[str, str] = {}
        self.results: dict[str, dict] = {}

    async def run(self) -> dict[str, Any]:
        """Run all MVP modules sequentially with context threading.

        Returns the assembled report data.
        """
        await self._update_job_status("running", started_at=datetime.utcnow())

        for idx, (name, ModuleClass) in enumerate(MVP_MODULES):
            logger.info(f"Running module {idx + 1}/{len(MVP_MODULES)}: {name}")
            await self._update_job_progress(idx)

            try:
                module = ModuleClass(self.channel_data, self.context)
                result = await module.execute(self.claude)
                self.results[name] = result
                # Thread the summary to subsequent modules
                self.context[name] = result.get("summary", "")

                # Persist intermediate results
                await self._save_intermediate_results()

            except Exception as e:
                # Critical modules (content_dna, growth_projection) fail the entire job
                if name in ("content_dna", "growth_projection"):
                    logger.error(f"Critical module {name} failed: {e}")
                    await self._update_job_status(
                        "failed",
                        error_message=f"Module {name} failed: {str(e)}",
                    )
                    raise
                else:
                    # Non-critical modules: mark as unavailable, continue
                    logger.warning(f"Non-critical module {name} failed: {e}, continuing")
                    self.results[name] = {
                        "module": name,
                        "status": "unavailable",
                        "error": str(e),
                    }

        report_data = self._assemble_report()
        await self._update_job_status("complete", completed_at=datetime.utcnow())
        return report_data

    def _assemble_report(self) -> dict[str, Any]:
        """Assemble the final report from all module results."""
        return {
            "version": 1,
            "generated_at": datetime.utcnow().isoformat(),
            "channel": {
                "id": self.channel_data.get("channel", {}).get("id"),
                "title": self.channel_data.get("channel", {}).get("title"),
                "subscriber_count": self.channel_data.get("channel", {}).get("subscriber_count"),
            },
            "modules": self.results,
            "executive_summary": self.results.get("growth_projection", {}).get("summary", ""),
        }

    async def _update_job_status(
        self,
        status: str,
        error_message: str | None = None,
        started_at: datetime | None = None,
        completed_at: datetime | None = None,
    ):
        """Update the job status in the database."""
        updates = {"status": status}
        if error_message:
            updates["error_message"] = error_message

        set_clauses = [f"{k} = :{k}" for k in updates]
        if started_at:
            set_clauses.append("started_at = :started_at")
            updates["started_at"] = started_at
        if completed_at:
            set_clauses.append("completed_at = :completed_at")
            updates["completed_at"] = completed_at

        query = text(
            f"UPDATE analysis_jobs SET {', '.join(set_clauses)} WHERE id = :job_id"
        )
        updates["job_id"] = self.job_id
        await self.db.execute(query, updates)
        await self.db.commit()

    async def _update_job_progress(self, current_module: int):
        """Update which module is currently running."""
        await self.db.execute(
            text("UPDATE analysis_jobs SET current_module = :module WHERE id = :job_id"),
            {"module": current_module, "job_id": self.job_id},
        )
        await self.db.commit()

    async def _save_intermediate_results(self):
        """Save current results and context to the job for crash recovery."""
        await self.db.execute(
            text(
                "UPDATE analysis_jobs SET module_results = :results, accumulated_context = :context WHERE id = :job_id"
            ),
            {
                "results": str(self.results),  # JSONB handles dicts
                "context": str(self.context),
                "job_id": self.job_id,
            },
        )
        await self.db.commit()
