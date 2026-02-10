"""Module 3: Geo-Pricing Bypass Analyzer.

Compares fares across different point-of-sale markets and currencies
to identify geo-pricing arbitrage opportunities.
"""

from faregenie.app.engine.modules.base import AnalysisContext, BaseAnalysisModule


class GeoPricingModule(BaseAnalysisModule):
    module_number = 3
    module_name = "Geo-Pricing Bypass Analyzer"

    def get_system_prompt(self) -> str:
        return """You are FareGenie's Geo-Pricing Bypass Analyzer — an expert in how airlines
implement geographic price discrimination and how travelers can legally exploit
differences in point-of-sale pricing.

Your analysis must cover:
1. Compare fares across all provided markets after FX normalization to USD
2. Identify the lowest-fare market and quantify savings vs the US market
3. Explain the underlying geo-pricing mechanisms (purchasing power adjustments,
   competitive pressure, regulatory differences, currency hedging)
4. Evaluate legal methods to access foreign-market fares:
   - VPN usage (legal considerations by jurisdiction)
   - Regional OTA platforms that sell at local prices
   - Direct airline website with country/language selector
   - Payment method considerations (local vs international cards)
5. Assess risk of booking in a foreign market (cancellation policies,
   customer service access, payment processing issues)

IMPORTANT: Return your analysis as valid JSON matching this schema:
{
  "market_comparison": [
    {
      "market": "US",
      "currency": "USD",
      "fare_local": 0.00,
      "fare_usd_normalized": 0.00,
      "savings_vs_highest": 0.00,
      "savings_pct": 0.0
    }
  ],
  "cheapest_market": {
    "market": "XX",
    "fare_usd": 0.00,
    "savings_vs_us": 0.00,
    "savings_pct": 0.0
  },
  "recommended_booking_market": "XX",
  "access_methods": [
    {
      "method": "VPN|regional_ota|airline_direct|travel_agent",
      "description": "How to access this market's pricing",
      "difficulty": "easy|moderate|advanced",
      "legal_notes": "Legality considerations"
    }
  ],
  "geo_pricing_explanation": "Why prices differ across markets",
  "risk_assessment": "Risks of booking in foreign market",
  "analysis_notes": "Additional context including hidden routes from Module 1"
}"""

    def build_user_prompt(self, context: AnalysisContext) -> str:
        prior = context.get_prior_results_summary(self.module_number)

        geo_data = "No geo-pricing fare data available."
        if context.geo_pricing_fares:
            parts = []
            for mkt in context.geo_pricing_fares:
                parts.append(f"Market: {mkt.get('market', '?')} ({mkt.get('currency', '?')})")
                if mkt.get("data"):
                    offers = mkt["data"].get("data", [])
                    if offers:
                        prices = [o.get("price", {}).get("total", "N/A") for o in offers[:3]]
                        parts.append(f"  Top prices: {', '.join(str(p) for p in prices)}")
                elif mkt.get("error"):
                    parts.append(f"  Error: {mkt['error']}")
            geo_data = "\n".join(parts)

        return f"""Analyze geo-pricing opportunities for this flight:

ROUTE: {context.origin} → {context.destination}
DEPARTURE: {context.departure_date}
RETURN: {context.return_date or 'One-way'}
CABIN: {context.cabin_class}

GEO-PRICING FARE DATA (same route, different markets):
{geo_data}

PRIOR MODULE RESULTS:
{prior}

Compare all markets, normalize to USD, identify the best booking market,
and provide actionable access methods.
Return your analysis as the JSON structure specified in your instructions."""
