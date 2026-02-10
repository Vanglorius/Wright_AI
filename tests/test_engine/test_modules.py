"""Tests for analysis modules."""

from unittest.mock import AsyncMock, patch

import pytest

from faregenie.app.engine.modules.base import AnalysisContext, ModuleResult
from faregenie.app.engine.modules.hidden_route import HiddenRouteModule
from faregenie.app.engine.modules.manipulation import ManipulationModule
from faregenie.app.engine.modules.geo_pricing import GeoPricingModule
from faregenie.app.engine.modules.timing import TimingModule
from faregenie.app.engine.modules.fare_rules import FareRulesModule
from faregenie.app.engine.modules.ota_compare import OTACompareModule
from faregenie.app.engine.modules.price_watch import PriceWatchModule


class TestModuleAttributes:
    """Verify all modules have correct numbering and naming."""

    def test_module_numbers_are_sequential(self):
        modules = [
            HiddenRouteModule,
            ManipulationModule,
            GeoPricingModule,
            TimingModule,
            FareRulesModule,
            OTACompareModule,
            PriceWatchModule,
        ]
        for i, mod_cls in enumerate(modules, start=1):
            assert mod_cls.module_number == i, f"{mod_cls.__name__} has wrong module_number"

    def test_all_modules_have_names(self):
        modules = [
            HiddenRouteModule(),
            ManipulationModule(),
            GeoPricingModule(),
            TimingModule(),
            FareRulesModule(),
            OTACompareModule(),
            PriceWatchModule(),
        ]
        for mod in modules:
            assert mod.module_name, f"Module {mod.module_number} has no name"

    def test_all_modules_generate_prompts(self):
        context = AnalysisContext(
            origin="JFK",
            destination="LAX",
            departure_date="2026-04-15",
            cabin_class="economy",
            passengers=1,
        )
        modules = [
            HiddenRouteModule(),
            ManipulationModule(),
            GeoPricingModule(),
            TimingModule(),
            FareRulesModule(),
            OTACompareModule(),
            PriceWatchModule(),
        ]
        for mod in modules:
            system_prompt = mod.get_system_prompt()
            user_prompt = mod.build_user_prompt(context)
            assert len(system_prompt) > 100, f"Module {mod.module_number} system prompt too short"
            assert "JFK" in user_prompt, f"Module {mod.module_number} user prompt missing origin"
            assert "LAX" in user_prompt, f"Module {mod.module_number} user prompt missing destination"


class TestModuleAnalyze:
    """Test the analyze method with mocked Claude client."""

    @pytest.mark.asyncio
    async def test_hidden_route_analyze_success(self, mock_claude_response):
        module = HiddenRouteModule()
        context = AnalysisContext(
            origin="JFK", destination="LAX", departure_date="2026-04-15"
        )

        with patch("faregenie.app.engine.modules.base.claude_client") as mock_client:
            mock_client.analyze = AsyncMock(return_value=mock_claude_response)
            result = await module.analyze(context)

        assert result.status == "complete"
        assert result.module_number == 1
        assert result.module_name == "Hidden Route Scanner"
        assert result.input_tokens == 4000
        assert result.output_tokens == 2000
        assert 1 in context.module_results

    @pytest.mark.asyncio
    async def test_module_handles_api_error(self):
        module = HiddenRouteModule()
        context = AnalysisContext(
            origin="JFK", destination="LAX", departure_date="2026-04-15"
        )

        with patch("faregenie.app.engine.modules.base.claude_client") as mock_client:
            mock_client.analyze = AsyncMock(side_effect=Exception("API timeout"))
            result = await module.analyze(context)

        assert result.status == "failed"
        assert "API timeout" in result.error


class TestAnalysisContext:
    def test_format_fare_data_empty(self):
        context = AnalysisContext()
        assert "No fare data available" in context.format_fare_data()

    def test_format_fare_data_with_primary(self):
        context = AnalysisContext(primary_fares={"data": [{"price": {"total": "350"}}]})
        result = context.format_fare_data()
        assert "Primary route fares" in result

    def test_prior_results_summary_empty(self):
        context = AnalysisContext()
        result = context.get_prior_results_summary(1)
        assert "No prior module results" in result

    def test_prior_results_summary_with_data(self):
        context = AnalysisContext()
        context.module_results[1] = {
            "module_name": "Hidden Route Scanner",
            "content": {"top_recommendation": "Fly from EWR"},
        }
        result = context.get_prior_results_summary(2)
        assert "Module 1" in result
        assert "Hidden Route Scanner" in result
