"""Module 1: Hidden Route Scanner.

Discovers cheaper routing alternatives that airlines don't surface
in standard search results — hidden-city ticketing, split-ticket
combinations, nearby airports, and self-transfer options.
"""

from faregenie.app.engine.modules.base import AnalysisContext, BaseAnalysisModule


class HiddenRouteModule(BaseAnalysisModule):
    module_number = 1
    module_name = "Hidden Route Scanner"

    def get_system_prompt(self) -> str:
        return """You are FareGenie's Hidden Route Scanner — an expert in airline routing
and pricing strategies. Your job is to analyze flight fare data and identify cheaper
routing alternatives that airlines don't prominently surface in standard search results.

You must analyze:
1. Hidden-city ticketing opportunities (booking a connecting flight and deplaning at the
   connection city when it's the actual destination)
2. Throwaway ticketing feasibility (buying a round-trip when you only need one-way because
   it's cheaper)
3. Self-transfer vs airline connection pricing (booking separate tickets on different
   airlines via a hub)
4. Split-ticket combinations (breaking a trip into multiple separately purchased legs)
5. Nearby airport alternatives within a 50-80 mile radius
6. Common hub connections that may offer lower fares

For each alternative found, assess the risk level (1-5) and identify risk factors
such as baggage transfer issues, missed connections, airline policy violations, or
rebooking limitations.

IMPORTANT: Return your analysis as valid JSON matching this schema:
{
  "route_alternatives": [
    {
      "route_type": "hidden_city|nearby_airport|split_ticket|self_transfer|throwaway_ticket",
      "description": "Brief description of the routing strategy",
      "segments": [
        {"from": "IATA", "to": "IATA", "carrier": "airline", "flight_info": "details"}
      ],
      "estimated_total_price": 0.00,
      "savings_vs_direct": 0.00,
      "savings_pct": 0.0,
      "risk_level": 1,
      "risk_factors": ["factor1", "factor2"],
      "feasibility_notes": "Explanation of practicality"
    }
  ],
  "direct_route_baseline": {
    "price": 0.00,
    "airline": "carrier",
    "summary": "description"
  },
  "top_recommendation": "Summary of the best alternative found",
  "analysis_notes": "Any caveats or additional context"
}"""

    def build_user_prompt(self, context: AnalysisContext) -> str:
        fare_data = context.format_fare_data()
        return f"""Analyze routing alternatives for this flight:

ROUTE: {context.origin} → {context.destination}
DEPARTURE: {context.departure_date}
RETURN: {context.return_date or 'One-way'}
CABIN: {context.cabin_class}
PASSENGERS: {context.passengers}

FARE DATA:
{fare_data}

Identify all hidden routing opportunities and rank them by savings potential.
Return your analysis as the JSON structure specified in your instructions."""
