"""Tests for Pydantic request/response schemas."""

import pytest
from pydantic import ValidationError

from faregenie.app.api.v1.schemas import AnalysisRequest, MonitorCreateRequest


class TestAnalysisRequest:
    def test_valid_request(self):
        req = AnalysisRequest(
            origin_iata="JFK",
            destination_iata="LAX",
            departure_date="2026-04-15",
        )
        assert req.origin_iata == "JFK"
        assert req.destination_iata == "LAX"
        assert req.cabin_class == "economy"
        assert req.passengers == 1

    def test_iata_uppercased(self):
        req = AnalysisRequest(
            origin_iata="jfk",
            destination_iata="lax",
            departure_date="2026-04-15",
        )
        assert req.origin_iata == "JFK"
        assert req.destination_iata == "LAX"

    def test_invalid_cabin_class(self):
        with pytest.raises(ValidationError):
            AnalysisRequest(
                origin_iata="JFK",
                destination_iata="LAX",
                departure_date="2026-04-15",
                cabin_class="luxury",
            )

    def test_passenger_limits(self):
        with pytest.raises(ValidationError):
            AnalysisRequest(
                origin_iata="JFK",
                destination_iata="LAX",
                departure_date="2026-04-15",
                passengers=10,
            )

    def test_iata_length_validation(self):
        with pytest.raises(ValidationError):
            AnalysisRequest(
                origin_iata="JFKK",
                destination_iata="LAX",
                departure_date="2026-04-15",
            )

    def test_round_trip(self):
        req = AnalysisRequest(
            origin_iata="JFK",
            destination_iata="LAX",
            departure_date="2026-04-15",
            return_date="2026-04-22",
        )
        assert req.return_date == "2026-04-22"


class TestMonitorCreateRequest:
    def test_valid_monitor(self):
        req = MonitorCreateRequest(
            origin_iata="JFK",
            destination_iata="LAX",
            departure_date="2026-04-15",
            baseline_price=350.00,
        )
        assert req.alert_threshold_pct == 5.0

    def test_threshold_limits(self):
        with pytest.raises(ValidationError):
            MonitorCreateRequest(
                origin_iata="JFK",
                destination_iata="LAX",
                departure_date="2026-04-15",
                baseline_price=350.00,
                alert_threshold_pct=0.5,  # below minimum of 1.0
            )
