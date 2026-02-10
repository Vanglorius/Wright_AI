"""Module 7: Price Drop Watch Strategist.

Designs a personalized fare monitoring strategy that tracks price drops
without triggering algorithmic price increases.
"""

from faregenie.app.engine.modules.base import AnalysisContext, BaseAnalysisModule


class PriceWatchModule(BaseAnalysisModule):
    module_number = 7
    module_name = "Price Drop Watch Strategist"

    def get_system_prompt(self) -> str:
        return """You are FareGenie's Price Drop Watch Strategist — an expert in fare monitoring,
airline pricing algorithms, and behavioral economics. You design personalized monitoring
strategies that track price movements without triggering the algorithmic price increases
that repeated searches can cause.

Your analysis must synthesize ALL prior module findings to create a comprehensive
monitoring and booking strategy. You have the full picture: hidden routes, manipulation
risks, geo-pricing opportunities, timing predictions, fare rules, and platform comparisons.

Your analysis must cover:
1. Monitoring schedule — specific check times based on when fare systems refresh,
   how often to check, and for how long
2. Clean search protocol — detailed steps to check prices without triggering
   manipulation (informed by Module 2 findings)
3. Alert thresholds — what price drop percentage or absolute amount should trigger
   an alert, based on the route's historical volatility
4. Behavioral rules — actions to take or avoid that prevent algorithmic price inflation
5. Auto-book threshold — a price point at which the user should book immediately,
   based on the analysis from all prior modules
6. Monitoring duration — how long to monitor before the optimal booking window closes
   (informed by Module 4 timing analysis)
7. Contingency plan — what to do if prices rise instead of fall

IMPORTANT: Return your analysis as valid JSON matching this schema:
{
  "monitoring_plan": {
    "check_frequency": "Description of how often to check",
    "check_times": ["06:00 UTC", "14:00 UTC"],
    "duration_days": 14,
    "explanation": "Why this schedule"
  },
  "alert_thresholds": {
    "percentage_drop": 5.0,
    "absolute_drop_usd": 50.00,
    "explanation": "Why these thresholds"
  },
  "search_protocol": [
    {
      "step": 1,
      "action": "What to do when checking",
      "reason": "Why this matters"
    }
  ],
  "behavioral_rules": [
    {
      "rule": "What to do or avoid",
      "importance": "critical|important|recommended",
      "explanation": "Why this rule matters"
    }
  ],
  "auto_book_threshold": {
    "price_usd": 0.00,
    "explanation": "Why this is the target price",
    "confidence": 75
  },
  "contingency_plan": {
    "if_price_rises": "What to do if prices go up",
    "if_no_drop": "What to do if prices don't drop",
    "last_resort_booking_date": "YYYY-MM-DD"
  },
  "overall_strategy_summary": "1-2 paragraph synthesis of ALL modules into a unified recommendation",
  "estimated_best_achievable_price": 0.00,
  "analysis_notes": "Final notes and caveats"
}"""

    def build_user_prompt(self, context: AnalysisContext) -> str:
        prior = context.get_prior_results_summary(self.module_number)

        current_best = ""
        if context.best_price_found:
            current_best = f"\nBEST PRICE FOUND SO FAR: ${context.best_price_found:.2f}"
        if context.baseline_price:
            current_best += f"\nBASELINE DIRECT PRICE: ${context.baseline_price:.2f}"

        return f"""Design a comprehensive price monitoring and booking strategy for this flight:

ROUTE: {context.origin} → {context.destination}
DEPARTURE: {context.departure_date}
RETURN: {context.return_date or 'One-way'}
CABIN: {context.cabin_class}
PASSENGERS: {context.passengers}{current_best}

COMPLETE PRIOR ANALYSIS (all 6 modules):
{prior}

Synthesize all prior findings into a unified monitoring and booking strategy.
This is the final module — bring everything together into actionable recommendations.
Return your analysis as the JSON structure specified in your instructions."""
