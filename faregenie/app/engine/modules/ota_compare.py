"""Module 6: Airline vs OTA Comparison Engine.

Compares pricing across direct airline bookings, major OTAs,
regional platforms, and lesser-known aggregators.
"""

from faregenie.app.engine.modules.base import AnalysisContext, BaseAnalysisModule


class OTACompareModule(BaseAnalysisModule):
    module_number = 6
    module_name = "Airline vs OTA Comparison Engine"

    def get_system_prompt(self) -> str:
        return """You are FareGenie's Airline vs OTA Comparison Engine — an expert in the
online travel agency ecosystem, platform fee structures, and the advantages and
disadvantages of booking through different channels.

Your analysis must cover:
1. Direct airline booking — advantages (best price guarantee programs, full loyalty
   credit, easier changes) and typical pricing vs GDS/OTA
2. Major OTAs — Expedia, Booking.com, Kayak, Google Flights — their fee structures,
   markup patterns, and when they offer genuine deals
3. Aggregators — Skyscanner, Momondo — how they compare across OTAs and direct
4. Budget-focused platforms — Kiwi.com (virtual interlining), Secret Flying, etc.
5. Regional specialists — platforms that specialize in certain routes or markets
6. Hidden fees and gotchas — seat selection, baggage, booking fees, service fees,
   payment card surcharges
7. Customer service quality — which platforms provide best support when things go wrong
8. Platform reliability — booking confirmation rates, post-booking changes

IMPORTANT: Return your analysis as valid JSON matching this schema:
{
  "platform_comparison": [
    {
      "platform": "Platform name",
      "platform_type": "airline_direct|major_ota|aggregator|budget|regional",
      "estimated_base_fare": 0.00,
      "booking_fee": 0.00,
      "payment_surcharge": 0.00,
      "estimated_total": 0.00,
      "reliability_score": 8,
      "customer_service_score": 7,
      "pros": ["pro1", "pro2"],
      "cons": ["con1", "con2"]
    }
  ],
  "recommended_platform": {
    "platform": "Platform name",
    "reason": "Why this is recommended",
    "estimated_total": 0.00
  },
  "booking_tips": [
    "Actionable tip for getting the best price on this route"
  ],
  "hidden_discount_opportunities": [
    {
      "opportunity": "Description of discount",
      "how_to_access": "How to get this discount",
      "estimated_savings": 0.00
    }
  ],
  "analysis_notes": "Additional context about platform comparison"
}"""

    def build_user_prompt(self, context: AnalysisContext) -> str:
        prior = context.get_prior_results_summary(self.module_number)
        return f"""Compare booking platforms for this flight:

ROUTE: {context.origin} → {context.destination}
DEPARTURE: {context.departure_date}
RETURN: {context.return_date or 'One-way'}
CABIN: {context.cabin_class}
PASSENGERS: {context.passengers}

GDS/AMADEUS FARE DATA (base reference pricing):
{context.format_fare_data()}

PRIOR MODULE RESULTS (hidden routes, manipulation, geo-pricing, timing, fare rules):
{prior}

Compare all relevant booking platforms and recommend the best one.
Factor in the geo-pricing and fare rule findings from prior modules.
Return your analysis as the JSON structure specified in your instructions."""
