"""Structured output parser with JSON schema validation."""

import json
import logging

logger = logging.getLogger(__name__)

# Expected top-level keys for each module's output
MODULE_SCHEMAS: dict[int, list[str]] = {
    1: ["route_alternatives", "direct_route_baseline", "top_recommendation"],
    2: ["manipulation_risk_score", "detected_signals", "clean_search_protocol"],
    3: ["market_comparison", "cheapest_market", "recommended_booking_market"],
    4: ["optimal_booking_window", "best_booking_days", "buy_now_recommendation"],
    5: ["fare_classes_available", "recommended_fare_class", "exploitation_strategies"],
    6: ["platform_comparison", "recommended_platform", "booking_tips"],
    7: ["monitoring_plan", "alert_thresholds", "search_protocol", "auto_book_threshold"],
}


def validate_module_output(module_number: int, content: dict | list | str) -> dict:
    """Validate and normalize a module's output against its expected schema.

    Returns a dict with 'valid' (bool), 'data' (normalized output),
    and 'warnings' (list of issues found).
    """
    warnings: list[str] = []

    if isinstance(content, str):
        try:
            content = json.loads(content)
        except json.JSONDecodeError:
            return {
                "valid": False,
                "data": {"raw_text": content},
                "warnings": ["Output was not valid JSON; stored as raw text"],
            }

    if isinstance(content, list):
        content = {"items": content}
        warnings.append("Output was a JSON array; wrapped in object")

    if not isinstance(content, dict):
        return {
            "valid": False,
            "data": {"raw_output": str(content)},
            "warnings": ["Output was not a JSON object"],
        }

    # Check for expected keys
    expected_keys = MODULE_SCHEMAS.get(module_number, [])
    missing = [k for k in expected_keys if k not in content]
    if missing:
        warnings.append(f"Missing expected keys: {missing}")

    return {
        "valid": len(missing) == 0,
        "data": content,
        "warnings": warnings,
    }


def extract_savings_estimate(module_results: dict[int, dict]) -> tuple[float | None, float | None]:
    """Extract best price and total savings estimate from module results.

    Returns (best_price_found, total_savings_estimate).
    """
    best_price = None
    baseline = None

    # Module 1: check route alternatives
    m1 = module_results.get(1, {}).get("content", {})
    if isinstance(m1, dict):
        direct = m1.get("direct_route_baseline", {})
        if isinstance(direct, dict) and direct.get("price"):
            baseline = float(direct["price"])
        alts = m1.get("route_alternatives", [])
        if isinstance(alts, list):
            for alt in alts:
                if isinstance(alt, dict) and alt.get("estimated_total_price"):
                    price = float(alt["estimated_total_price"])
                    if best_price is None or price < best_price:
                        best_price = price

    # Module 3: check geo-pricing
    m3 = module_results.get(3, {}).get("content", {})
    if isinstance(m3, dict):
        cheapest = m3.get("cheapest_market", {})
        if isinstance(cheapest, dict) and cheapest.get("fare_usd"):
            geo_price = float(cheapest["fare_usd"])
            if best_price is None or geo_price < best_price:
                best_price = geo_price

    # Module 6: check platform comparison
    m6 = module_results.get(6, {}).get("content", {})
    if isinstance(m6, dict):
        rec = m6.get("recommended_platform", {})
        if isinstance(rec, dict) and rec.get("estimated_total"):
            plat_price = float(rec["estimated_total"])
            if best_price is None or plat_price < best_price:
                best_price = plat_price

    savings = None
    if baseline is not None and best_price is not None and best_price < baseline:
        savings = baseline - best_price

    return best_price, savings
