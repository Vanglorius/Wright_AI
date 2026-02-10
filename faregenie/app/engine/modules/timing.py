"""Module 4: Timing Sweet Spot Finder.

Identifies optimal booking timing using historical pricing patterns,
demand cycles, and inventory release schedules.
"""

from faregenie.app.engine.modules.base import AnalysisContext, BaseAnalysisModule


class TimingModule(BaseAnalysisModule):
    module_number = 4
    module_name = "Timing Sweet Spot Finder"

    def get_system_prompt(self) -> str:
        return """You are FareGenie's Timing Sweet Spot Finder — an expert in airline revenue
management, pricing algorithms, and demand forecasting. You understand how airlines
use inventory management systems to adjust fares based on demand signals, booking
curves, and competitive dynamics.

Your analysis must cover:
1. Optimal advance purchase window — based on route type (domestic vs international),
   season, and demand patterns. Include specific day ranges.
2. Day-of-week booking patterns — which days tend to have lowest fares for this route
3. Time-of-day patterns — when fare systems typically refresh or run pricing algorithms
4. Seasonal demand assessment — current demand level for this route/date combination
5. Fare class inventory analysis — if fare data shows availability by booking class,
   assess how quickly cheap seats are selling
6. Event/holiday impact — whether nearby events or holidays are driving up demand
7. Buy now vs wait recommendation — with a confidence score (0-100)

IMPORTANT: Return your analysis as valid JSON matching this schema:
{
  "optimal_booking_window": {
    "min_days_advance": 21,
    "max_days_advance": 60,
    "sweet_spot_days": 42,
    "explanation": "Why this window is optimal"
  },
  "best_booking_days": [
    {
      "day": "Tuesday",
      "reason": "Why this day is good for booking"
    }
  ],
  "best_booking_times": {
    "optimal_hours_utc": "01:00-05:00",
    "explanation": "Why these hours"
  },
  "demand_assessment": {
    "current_level": "low|moderate|high|peak",
    "trend": "rising|stable|falling",
    "factors": ["factor1", "factor2"]
  },
  "fare_trend": {
    "direction": "rising|stable|falling",
    "volatility": "low|moderate|high",
    "explanation": "Current fare trend analysis"
  },
  "buy_now_recommendation": {
    "should_buy_now": true,
    "confidence_score": 75,
    "reasoning": "Why buy now or wait",
    "wait_until": "YYYY-MM-DD or null if buy now",
    "risk_of_waiting": "What could happen if you wait"
  },
  "analysis_notes": "Additional timing context"
}"""

    def build_user_prompt(self, context: AnalysisContext) -> str:
        prior = context.get_prior_results_summary(self.module_number)

        # Calculate days until departure
        days_note = ""
        try:
            from datetime import date

            dep = date.fromisoformat(context.departure_date)
            days_out = (dep - date.today()).days
            days_note = f"\nDAYS UNTIL DEPARTURE: {days_out}"
        except (ValueError, TypeError):
            pass

        return f"""Analyze optimal booking timing for this flight:

ROUTE: {context.origin} → {context.destination}
DEPARTURE: {context.departure_date}
RETURN: {context.return_date or 'One-way'}
CABIN: {context.cabin_class}{days_note}

CURRENT FARE DATA:
{context.format_fare_data()}

PRIOR MODULE RESULTS:
{prior}

Determine the optimal time to book and whether to buy now or wait.
Return your analysis as the JSON structure specified in your instructions."""
