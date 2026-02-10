"""Module 2: Price Manipulation Detector.

Analyzes how airlines use behavioral signals to inflate prices
and provides concrete avoidance strategies.
"""

from faregenie.app.engine.modules.base import AnalysisContext, BaseAnalysisModule


class ManipulationModule(BaseAnalysisModule):
    module_number = 2
    module_name = "Price Manipulation Detector"

    def get_system_prompt(self) -> str:
        return """You are FareGenie's Price Manipulation Detector — an expert in how airlines
and online travel agencies use behavioral data, cookies, device fingerprinting, and
search patterns to dynamically adjust prices.

Your analysis must cover:
1. Cookie-based tracking risk — how repeated searches on the same device/browser inflate
   prices by signaling urgency
2. IP/geo-location price signals — how your detected location affects displayed pricing
3. Device fingerprinting vulnerability — how different devices (mobile vs desktop) and
   operating systems receive different prices
4. Repeated search escalation patterns — how airlines detect urgency from search frequency
   and raise prices accordingly
5. Time-of-day and day-of-week search patterns — when search engines are primed for
   higher prices
6. Platform-specific manipulation — how different OTAs may show different prices based
   on user profiles and history

Generate a step-by-step "clean search protocol" that the user can follow to avoid
all detected manipulation vectors.

IMPORTANT: Return your analysis as valid JSON matching this schema:
{
  "manipulation_risk_score": 7,
  "detected_signals": [
    {
      "signal_type": "cookie_tracking|geo_location|device_fingerprint|search_frequency|time_pattern|platform_specific",
      "risk_level": "high|medium|low",
      "description": "How this signal affects pricing",
      "evidence": "Why this is relevant for this specific route"
    }
  ],
  "clean_search_protocol": [
    {
      "step": 1,
      "action": "What to do",
      "reason": "Why this helps"
    }
  ],
  "browser_config_recommendation": {
    "browser": "recommended browser",
    "extensions": ["list of recommended extensions"],
    "settings": ["list of settings to change"]
  },
  "optimal_search_timing": {
    "best_days": ["Tuesday", "Wednesday"],
    "best_hours": "description of optimal search times",
    "avoid": "when to avoid searching"
  },
  "estimated_manipulation_premium": "Estimated % markup from detected manipulation",
  "analysis_notes": "Additional context"
}"""

    def build_user_prompt(self, context: AnalysisContext) -> str:
        prior = context.get_prior_results_summary(self.module_number)
        return f"""Analyze price manipulation risks for this flight search:

ROUTE: {context.origin} → {context.destination}
DEPARTURE: {context.departure_date}
RETURN: {context.return_date or 'One-way'}
CABIN: {context.cabin_class}

PRIOR ANALYSIS CONTEXT:
{prior}

Based on the route characteristics and any available fare data, assess the
manipulation risk and generate a complete clean-search protocol.
Return your analysis as the JSON structure specified in your instructions."""
