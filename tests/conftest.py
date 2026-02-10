"""Shared test fixtures for FareGenie."""

import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest

from faregenie.app.engine.modules.base import AnalysisContext


@pytest.fixture
def sample_context() -> AnalysisContext:
    """Create a sample analysis context for testing."""
    return AnalysisContext(
        origin="JFK",
        destination="LAX",
        departure_date="2026-04-15",
        return_date="2026-04-22",
        cabin_class="economy",
        passengers=1,
        flexible_dates=False,
        primary_fares={
            "data": [
                {
                    "price": {"total": "350.00", "currency": "USD"},
                    "itineraries": [
                        {
                            "segments": [
                                {
                                    "departure": {"iataCode": "JFK"},
                                    "arrival": {"iataCode": "LAX"},
                                    "carrierCode": "AA",
                                }
                            ]
                        }
                    ],
                }
            ]
        },
    )


@pytest.fixture
def mock_claude_response() -> dict:
    """Sample response from Claude API."""
    return {
        "content": {
            "route_alternatives": [
                {
                    "route_type": "nearby_airport",
                    "description": "Fly from EWR instead of JFK",
                    "segments": [{"from": "EWR", "to": "LAX", "carrier": "UA"}],
                    "estimated_total_price": 280.00,
                    "savings_vs_direct": 70.00,
                    "savings_pct": 20.0,
                    "risk_level": 1,
                    "risk_factors": ["Ground transport to EWR needed"],
                    "feasibility_notes": "EWR is easily accessible from NYC",
                }
            ],
            "direct_route_baseline": {
                "price": 350.00,
                "airline": "AA",
                "summary": "Direct JFK-LAX on American Airlines",
            },
            "top_recommendation": "Consider EWR-LAX on United for $70 savings",
            "analysis_notes": "Multiple nearby airport options available",
        },
        "raw_text": "{}",
        "input_tokens": 4000,
        "output_tokens": 2000,
        "execution_time_ms": 3500,
    }
