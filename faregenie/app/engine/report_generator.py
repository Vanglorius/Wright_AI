"""Unified report assembler that combines all 7 module outputs."""

import logging

from faregenie.app.engine.modules.base import ModuleResult

logger = logging.getLogger(__name__)

MODULE_NAMES = {
    1: "Hidden Route Scanner",
    2: "Price Manipulation Detector",
    3: "Geo-Pricing Bypass Analyzer",
    4: "Timing Sweet Spot Finder",
    5: "Fare Rule Exploiter",
    6: "Airline vs OTA Comparison",
    7: "Price Drop Watch Strategist",
}


def generate_report_summary(module_results: list[ModuleResult]) -> str:
    """Generate a human-readable summary from all module results.

    This creates a concise summary highlighting the top findings
    from each module and an overall recommendation.
    """
    completed = [r for r in module_results if r.status == "complete"]
    failed = [r for r in module_results if r.status == "failed"]
    degraded = [r for r in module_results if r.status == "degraded"]

    lines = [
        f"FareGenie Analysis Report",
        f"{'=' * 40}",
        f"Modules completed: {len(completed)}/7",
    ]

    if failed:
        lines.append(f"Modules failed: {', '.join(r.module_name for r in failed)}")
    if degraded:
        lines.append(f"Modules degraded: {', '.join(r.module_name for r in degraded)}")

    lines.append("")

    for result in sorted(module_results, key=lambda r: r.module_number):
        lines.append(f"--- Module {result.module_number}: {result.module_name} ---")
        if result.status != "complete":
            lines.append(f"  Status: {result.status}")
            if result.error:
                lines.append(f"  Error: {result.error}")
            lines.append("")
            continue

        content = result.content
        if isinstance(content, dict):
            summary = _extract_module_highlight(result.module_number, content)
            lines.append(f"  {summary}")
        elif isinstance(content, str):
            lines.append(f"  {content[:300]}")
        lines.append("")

    lines.append("=" * 40)
    lines.append(_generate_overall_recommendation(module_results))

    return "\n".join(lines)


def _extract_module_highlight(module_number: int, content: dict) -> str:
    """Extract the key highlight from a module's result."""
    extractors = {
        1: lambda c: c.get("top_recommendation", "See route alternatives above"),
        2: lambda c: f"Manipulation risk: {c.get('manipulation_risk_score', 'N/A')}/10",
        3: lambda c: (
            f"Best market: {c.get('cheapest_market', {}).get('market', 'N/A')} "
            f"(saves {c.get('cheapest_market', {}).get('savings_pct', 0):.1f}%)"
        ),
        4: lambda c: (
            f"{'Buy now' if c.get('buy_now_recommendation', {}).get('should_buy_now') else 'Wait'} "
            f"(confidence: {c.get('buy_now_recommendation', {}).get('confidence_score', 'N/A')}%)"
        ),
        5: lambda c: c.get("combined_recommendation", "See fare class analysis above"),
        6: lambda c: (
            f"Recommended: {c.get('recommended_platform', {}).get('platform', 'N/A')} "
            f"— {c.get('recommended_platform', {}).get('reason', '')}"
        ),
        7: lambda c: c.get("overall_strategy_summary", "See monitoring plan above"),
    }
    extractor = extractors.get(module_number, lambda c: str(c)[:200])
    try:
        return extractor(content)
    except Exception:
        return "Result available — see detailed module output"


def _generate_overall_recommendation(module_results: list[ModuleResult]) -> str:
    """Generate a top-level recommendation synthesizing all modules."""
    completed = {r.module_number: r for r in module_results if r.status == "complete"}

    parts = ["OVERALL RECOMMENDATION:"]

    # Timing guidance from Module 4
    m4 = completed.get(4)
    if m4 and isinstance(m4.content, dict):
        buy_rec = m4.content.get("buy_now_recommendation", {})
        if isinstance(buy_rec, dict):
            if buy_rec.get("should_buy_now"):
                parts.append("- Book NOW — timing analysis indicates prices are likely to rise")
            else:
                parts.append(
                    f"- Consider WAITING — "
                    f"{buy_rec.get('reasoning', 'prices may drop')}"
                )

    # Platform recommendation from Module 6
    m6 = completed.get(6)
    if m6 and isinstance(m6.content, dict):
        rec = m6.content.get("recommended_platform", {})
        if isinstance(rec, dict) and rec.get("platform"):
            parts.append(f"- Book through: {rec['platform']}")

    # Monitoring strategy from Module 7
    m7 = completed.get(7)
    if m7 and isinstance(m7.content, dict):
        auto_book = m7.content.get("auto_book_threshold", {})
        if isinstance(auto_book, dict) and auto_book.get("price_usd"):
            parts.append(f"- Auto-book target: ${auto_book['price_usd']:.2f}")

    if len(parts) == 1:
        parts.append("- Review individual module results for detailed recommendations")

    return "\n".join(parts)
