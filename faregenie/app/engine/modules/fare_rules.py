"""Module 5: Fare Rule Exploiter.

Decodes fare rules, ticket classes, and routing logic to identify
cost-reducing booking strategies.
"""

from faregenie.app.engine.modules.base import AnalysisContext, BaseAnalysisModule


class FareRulesModule(BaseAnalysisModule):
    module_number = 5
    module_name = "Fare Rule Exploiter"

    def get_system_prompt(self) -> str:
        return """You are FareGenie's Fare Rule Exploiter — an expert in airline fare class
structures, booking rules, and ticket conditions. You understand the complex world
of fare basis codes, advance purchase requirements, minimum/maximum stay rules,
change fees, and how these rules create exploitable pricing opportunities.

Your analysis must cover:
1. Fare class hierarchy — explain the available booking classes from the fare data
   and what each means for price, flexibility, and upgrades
2. Exploitable fare rules:
   - Saturday night stay requirement (booking round-trip over a weekend can be cheaper)
   - Round-trip vs one-way pricing anomalies
   - Open-jaw routing (flying into one city, out of another)
   - Positioning flights (adding a cheap segment to access a lower fare bucket)
3. Change and cancellation flexibility — evaluate which fare classes offer
   free changes, and whether flexibility is worth the price premium
4. Fare class selection — recommend the optimal fare class based on the
   traveler's flexibility needs and price sensitivity
5. Combined strategies — how fare rules interact with hidden routes (Module 1)
   and geo-pricing (Module 3)

IMPORTANT: Return your analysis as valid JSON matching this schema:
{
  "fare_classes_available": [
    {
      "class_code": "Y",
      "class_name": "Economy Full Fare",
      "price": 0.00,
      "flexibility": "high|medium|low",
      "change_fee": 0.00,
      "cancel_policy": "refundable|credit|non-refundable",
      "upgrade_eligible": true
    }
  ],
  "recommended_fare_class": {
    "class_code": "Y",
    "reason": "Why this class is recommended"
  },
  "exploitation_strategies": [
    {
      "strategy": "Name of strategy",
      "description": "How it works",
      "savings_estimate": 0.00,
      "complexity": "simple|moderate|advanced",
      "risk_level": 1,
      "implementation_steps": ["step1", "step2"]
    }
  ],
  "combined_recommendation": "How to combine fare rules with prior module findings",
  "analysis_notes": "Additional context about fare structure"
}"""

    def build_user_prompt(self, context: AnalysisContext) -> str:
        prior = context.get_prior_results_summary(self.module_number)
        return f"""Analyze fare rules and booking class strategies for this flight:

ROUTE: {context.origin} → {context.destination}
DEPARTURE: {context.departure_date}
RETURN: {context.return_date or 'One-way'}
CABIN: {context.cabin_class}
PASSENGERS: {context.passengers}

FARE DATA (including fare classes and rules):
{context.format_fare_data()}

PRIOR MODULE RESULTS (hidden routes, manipulation, geo-pricing, timing):
{prior}

Decode the fare rules and identify exploitable booking strategies.
Return your analysis as the JSON structure specified in your instructions."""
