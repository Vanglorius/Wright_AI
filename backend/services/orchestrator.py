import logging
from datetime import datetime

import anthropic
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from models.database import AnalysisJob
from services.modules.m1_fit_analyzer import FitAnalyzerModule
from services.modules.m2_ats_optimizer import ATSOptimizerModule
from services.modules.m3_company_intel import CompanyIntelModule
from services.modules.m4_interview_prep import InterviewPrepModule
from services.modules.m5_cover_letter import CoverLetterModule
from services.modules.m6_salary_negotiation import SalaryNegotiationModule
from services.modules.m7_application_strategy import ApplicationStrategyModule

logger = logging.getLogger(__name__)
settings = get_settings()

# Ordered pipeline: each module receives accumulated context from all prior modules
PIPELINE_MODULES = [
    ("fit_analysis", FitAnalyzerModule),
    ("ats_optimization", ATSOptimizerModule),
    ("company_intel", CompanyIntelModule),
    ("interview_prep", InterviewPrepModule),
    ("cover_letter", CoverLetterModule),
    ("salary_negotiation", SalaryNegotiationModule),
    ("application_strategy", ApplicationStrategyModule),
]

# MVP pipeline (Phase 1): only modules 1, 2, and 7
MVP_MODULES = [
    ("fit_analysis", FitAnalyzerModule),
    ("ats_optimization", ATSOptimizerModule),
    ("application_strategy", ApplicationStrategyModule),
]


class ApplicationAnalysisPipeline:
    """Orchestrates the 7-module AI analysis pipeline with context threading."""

    def __init__(
        self,
        resume_text: str,
        job_posting: dict,
        job: AnalysisJob,
        db: AsyncSession,
        full_pipeline: bool = True,
    ):
        self.resume_text = resume_text
        self.job_posting = job_posting
        self.job = job
        self.db = db
        self.full_pipeline = full_pipeline
        self.context: dict = {}
        self.results: dict = {}
        self.client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def run(self) -> dict:
        """Execute the full analysis pipeline sequentially with context threading."""
        modules = PIPELINE_MODULES if self.full_pipeline else MVP_MODULES
        total_modules = len(modules)

        self.job.status = "processing"
        self.job.started_at = datetime.utcnow()
        self.job.module_results = {}
        self.job.accumulated_context = {}
        await self.db.commit()

        for idx, (name, ModuleClass) in enumerate(modules):
            try:
                logger.info(f"Running module {idx + 1}/{total_modules}: {name}")

                # Update progress
                self.job.current_module = idx + 1
                self.job.progress_pct = round((idx / total_modules) * 100, 1)
                await self.db.commit()

                # Execute module with accumulated context
                module = ModuleClass(self.resume_text, self.job_posting, self.context)
                result = await module.execute(self.client)

                # Store result and feed forward context summary
                self.results[name] = result
                self.context[name] = result.get("summary", str(result)[:500])

                # Persist to database after each module
                self.job.module_results[name] = result
                self.job.accumulated_context[name] = self.context[name]
                await self.db.commit()

                logger.info(f"Module {name} completed successfully")

            except Exception as e:
                logger.error(f"Module {name} failed: {str(e)}")
                self.results[name] = {
                    "module": name,
                    "error": str(e),
                    "summary": f"Module failed: {str(e)}",
                }
                self.context[name] = f"Module failed: {str(e)}"
                self.job.module_results[name] = self.results[name]
                await self.db.commit()
                # Continue pipeline even if one module fails

        # Mark job as completed
        self.job.status = "completed"
        self.job.progress_pct = 100.0
        self.job.completed_at = datetime.utcnow()
        await self.db.commit()

        return self.results
