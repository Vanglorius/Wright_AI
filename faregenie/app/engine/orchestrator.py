"""Pipeline orchestrator that coordinates the 7-module analysis."""

import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from faregenie.app.engine.modules import ALL_MODULES
from faregenie.app.engine.modules.base import AnalysisContext, ModuleResult
from faregenie.app.engine.output_parser import extract_savings_estimate, validate_module_output
from faregenie.app.engine.report_generator import generate_report_summary
from faregenie.app.models.analysis import Analysis, AnalysisModule
from faregenie.app.services.amadeus_client import amadeus_client
from faregenie.app.services.fx_client import fx_client

logger = logging.getLogger(__name__)

MAX_RETRIES_PER_MODULE = 2


class AnalysisOrchestrator:
    """Coordinates the sequential execution of the 7-module analysis pipeline.

    Manages context threading, per-module error recovery, and progressive
    status updates to the database.
    """

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def run_full_analysis(self, analysis_id: uuid.UUID) -> None:
        """Execute the complete 7-module pipeline for an analysis.

        This is the main entry point called by the Celery worker.
        It fetches fare data, runs each module sequentially, and
        stores results progressively.
        """
        # Load the analysis record
        analysis = await self.db.get(Analysis, analysis_id)
        if not analysis:
            logger.error(f"Analysis {analysis_id} not found")
            return

        analysis.status = "processing"
        await self.db.commit()

        # Build the analysis context
        context = AnalysisContext(
            origin=analysis.origin_iata,
            destination=analysis.destination_iata,
            departure_date=analysis.departure_date,
            return_date=analysis.return_date,
            cabin_class=analysis.cabin_class,
            passengers=analysis.passengers,
            flexible_dates=analysis.flexible_dates,
        )

        # Phase 1: Fetch fare data
        try:
            await self._fetch_fare_data(context, analysis)
        except Exception as e:
            logger.warning(f"Fare data fetch failed for {analysis_id}: {e}")
            # Continue with AI-only analysis (Phase 1 MVP)

        # Phase 2: Run 7-module pipeline
        module_results: list[ModuleResult] = []

        for module_cls in ALL_MODULES:
            module = module_cls()
            result = await self._run_module_with_retry(module, context, analysis)
            module_results.append(result)

            # Store module result in database
            await self._store_module_result(analysis.id, result)

        # Phase 3: Generate report
        best_price, savings = extract_savings_estimate(context.module_results)
        report_summary = generate_report_summary(module_results)

        analysis.status = "complete"
        analysis.total_savings_estimate = savings
        analysis.best_price_found = best_price
        analysis.baseline_price = context.baseline_price
        analysis.report_summary = report_summary
        await self.db.commit()

        logger.info(
            f"Analysis {analysis_id} complete: "
            f"{sum(1 for r in module_results if r.status == 'complete')}/7 modules succeeded"
        )

    async def _fetch_fare_data(self, context: AnalysisContext, analysis: Analysis) -> None:
        """Fetch real-time fare data from Amadeus for the analysis context."""
        cabin_map = {
            "economy": "ECONOMY",
            "premium_economy": "PREMIUM_ECONOMY",
            "business": "BUSINESS",
            "first": "FIRST",
        }
        cabin = cabin_map.get(context.cabin_class, "ECONOMY")

        # Primary route fares
        try:
            primary = await amadeus_client.search_flights(
                origin=context.origin,
                destination=context.destination,
                departure_date=context.departure_date,
                return_date=context.return_date,
                adults=context.passengers,
                cabin_class=cabin,
            )
            context.primary_fares = primary

            # Extract baseline price
            offers = primary.get("data", [])
            if offers:
                prices = []
                for offer in offers:
                    try:
                        prices.append(float(offer["price"]["total"]))
                    except (KeyError, ValueError, TypeError):
                        pass
                if prices:
                    context.baseline_price = min(prices)
        except Exception as e:
            logger.warning(f"Primary fare fetch failed: {e}")

        # Geo-pricing fares (multiple markets)
        try:
            context.geo_pricing_fares = await amadeus_client.search_flights_multi_market(
                origin=context.origin,
                destination=context.destination,
                departure_date=context.departure_date,
                return_date=context.return_date,
                adults=context.passengers,
                cabin_class=cabin,
            )
        except Exception as e:
            logger.warning(f"Geo-pricing fare fetch failed: {e}")

    async def _run_module_with_retry(
        self,
        module,
        context: AnalysisContext,
        analysis: Analysis,
    ) -> ModuleResult:
        """Run a single module with retry logic."""
        last_error = None
        for attempt in range(MAX_RETRIES_PER_MODULE + 1):
            result = await module.analyze(context)
            if result.status == "complete":
                # Validate output structure
                validation = validate_module_output(result.module_number, result.content)
                if validation["warnings"]:
                    logger.info(
                        f"Module {result.module_number} validation warnings: "
                        f"{validation['warnings']}"
                    )
                return result
            last_error = result.error
            logger.warning(
                f"Module {module.module_number} attempt {attempt + 1} failed: {result.error}"
            )

        # All retries exhausted — mark as degraded
        logger.error(f"Module {module.module_number} failed after {MAX_RETRIES_PER_MODULE + 1} attempts")
        return ModuleResult(
            module_number=module.module_number,
            module_name=module.module_name,
            content={},
            status="degraded",
            error=f"Failed after retries: {last_error}",
        )

    async def _store_module_result(
        self, analysis_id: uuid.UUID, result: ModuleResult
    ) -> None:
        """Persist a module result to the database."""
        module_record = AnalysisModule(
            analysis_id=analysis_id,
            module_number=result.module_number,
            module_name=result.module_name,
            status=result.status,
            result_json=result.content if isinstance(result.content, dict) else {"raw": str(result.content)},
            token_usage_input=result.input_tokens,
            token_usage_output=result.output_tokens,
            execution_time_ms=result.execution_time_ms,
            error_message=result.error,
        )
        self.db.add(module_record)
        await self.db.commit()

    async def run_single_module(
        self, analysis_id: uuid.UUID, module_number: int
    ) -> ModuleResult | None:
        """Re-run a single module (for retry on individual module failures)."""
        analysis = await self.db.get(Analysis, analysis_id)
        if not analysis:
            return None

        context = AnalysisContext(
            origin=analysis.origin_iata,
            destination=analysis.destination_iata,
            departure_date=analysis.departure_date,
            return_date=analysis.return_date,
            cabin_class=analysis.cabin_class,
            passengers=analysis.passengers,
        )

        # Load existing module results into context
        for mod in analysis.modules:
            if mod.status == "complete" and mod.result_json:
                context.module_results[mod.module_number] = {
                    "module_name": mod.module_name,
                    "content": mod.result_json,
                }

        # Find and run the target module
        for module_cls in ALL_MODULES:
            if module_cls.module_number == module_number:
                module = module_cls()
                result = await self._run_module_with_retry(module, context, analysis)
                await self._store_module_result(analysis_id, result)
                return result

        return None
