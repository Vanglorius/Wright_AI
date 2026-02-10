"""Tests for the output parser module."""

from faregenie.app.engine.output_parser import (
    extract_savings_estimate,
    validate_module_output,
)


class TestValidateModuleOutput:
    def test_valid_module_1_output(self):
        content = {
            "route_alternatives": [{"route_type": "nearby_airport"}],
            "direct_route_baseline": {"price": 350.00},
            "top_recommendation": "Fly from EWR",
        }
        result = validate_module_output(1, content)
        assert result["valid"] is True
        assert result["data"] == content
        assert result["warnings"] == []

    def test_missing_keys_produces_warnings(self):
        content = {"route_alternatives": []}
        result = validate_module_output(1, content)
        assert result["valid"] is False
        assert len(result["warnings"]) > 0
        assert "Missing expected keys" in result["warnings"][0]

    def test_string_content_fallback(self):
        result = validate_module_output(1, "This is not JSON")
        assert result["valid"] is False
        assert "raw_text" in result["data"]

    def test_list_content_wrapped(self):
        content = [{"item": 1}, {"item": 2}]
        result = validate_module_output(1, content)
        assert "items" in result["data"]

    def test_json_string_is_parsed(self):
        import json

        content = json.dumps({"route_alternatives": [], "direct_route_baseline": {}, "top_recommendation": "test"})
        result = validate_module_output(1, content)
        assert result["valid"] is True


class TestExtractSavingsEstimate:
    def test_extracts_from_module_1(self):
        module_results = {
            1: {
                "content": {
                    "direct_route_baseline": {"price": 350.00},
                    "route_alternatives": [
                        {"estimated_total_price": 280.00},
                        {"estimated_total_price": 310.00},
                    ],
                }
            }
        }
        best_price, savings = extract_savings_estimate(module_results)
        assert best_price == 280.00
        assert savings == 70.00

    def test_extracts_from_module_3_geo_pricing(self):
        module_results = {
            3: {
                "content": {
                    "cheapest_market": {"market": "IN", "fare_usd": 250.00}
                }
            }
        }
        best_price, _ = extract_savings_estimate(module_results)
        assert best_price == 250.00

    def test_empty_results(self):
        best_price, savings = extract_savings_estimate({})
        assert best_price is None
        assert savings is None

    def test_no_savings_when_best_equals_baseline(self):
        module_results = {
            1: {
                "content": {
                    "direct_route_baseline": {"price": 350.00},
                    "route_alternatives": [{"estimated_total_price": 400.00}],
                }
            }
        }
        best_price, savings = extract_savings_estimate(module_results)
        assert savings is None  # No savings when alternative is more expensive
