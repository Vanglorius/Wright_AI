"""Tests for the FX client."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from faregenie.app.services.fx_client import FXClient


class TestFXClient:
    @pytest.mark.asyncio
    async def test_fallback_rates(self):
        """FX client should return fallback rates when API fails."""
        client = FXClient()
        client.api_key = "invalid"

        with patch("httpx.AsyncClient") as mock_http:
            mock_instance = AsyncMock()
            mock_http.return_value.__aenter__ = AsyncMock(return_value=mock_instance)
            mock_http.return_value.__aexit__ = AsyncMock(return_value=False)
            mock_instance.get = AsyncMock(side_effect=Exception("Network error"))

            rates = await client.get_rates()

        assert "USD" in rates
        assert "EUR" in rates
        assert rates["USD"] == 1.0

    @pytest.mark.asyncio
    async def test_convert_same_currency(self):
        """Converting to the same currency returns original amount."""
        client = FXClient()
        result = await client.convert(100.0, "USD", "USD")
        assert result == 100.0
