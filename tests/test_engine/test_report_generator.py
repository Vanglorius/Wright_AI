"""Tests for the report generator."""

from faregenie.app.engine.modules.base import ModuleResult
from faregenie.app.engine.report_generator import generate_report_summary


class TestGenerateReportSummary:
    def test_empty_results(self):
        report = generate_report_summary([])
        assert "Modules completed: 0/7" in report

    def test_all_complete(self):
        results = [
            ModuleResult(
                module_number=i,
                module_name=f"Module {i}",
                content={"test": "data"},
                status="complete",
            )
            for i in range(1, 8)
        ]
        report = generate_report_summary(results)
        assert "Modules completed: 7/7" in report

    def test_partial_failure(self):
        results = [
            ModuleResult(module_number=1, module_name="Module 1", content={}, status="complete"),
            ModuleResult(
                module_number=2,
                module_name="Module 2",
                content={},
                status="failed",
                error="API error",
            ),
        ]
        report = generate_report_summary(results)
        assert "Modules completed: 1/7" in report
        assert "Modules failed: Module 2" in report

    def test_timing_recommendation_included(self):
        results = [
            ModuleResult(
                module_number=4,
                module_name="Timing Sweet Spot Finder",
                content={
                    "buy_now_recommendation": {
                        "should_buy_now": True,
                        "confidence_score": 85,
                        "reasoning": "Prices rising",
                    }
                },
                status="complete",
            ),
        ]
        report = generate_report_summary(results)
        assert "Book NOW" in report
