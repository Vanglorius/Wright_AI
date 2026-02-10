"""Exchange rate service for currency normalization."""

import logging
from datetime import datetime, timedelta, timezone

import httpx

from faregenie.app.config import settings

logger = logging.getLogger(__name__)


class FXClient:
    """Fetches and caches exchange rates for geo-pricing normalization."""

    def __init__(self) -> None:
        self.api_key = settings.fx_api_key
        self.base_url = settings.fx_api_url
        self._rates: dict[str, float] = {}
        self._last_fetched: datetime | None = None
        self._cache_duration = timedelta(seconds=settings.cache_ttl_fx)

    async def get_rates(self, base_currency: str = "USD") -> dict[str, float]:
        """Get exchange rates relative to base currency.

        Returns a dict mapping currency codes to their rate vs the base.
        """
        now = datetime.now(tz=timezone.utc)
        if self._rates and self._last_fetched and (now - self._last_fetched) < self._cache_duration:
            return self._rates

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.base_url}/{self.api_key}/latest/{base_currency}"
                )
                response.raise_for_status()
                data = response.json()
                self._rates = data.get("conversion_rates", {})
                self._last_fetched = now
                return self._rates
        except Exception as e:
            logger.error(f"Failed to fetch exchange rates: {e}")
            if self._rates:
                return self._rates
            # Fallback rates (approximate)
            return {
                "USD": 1.0,
                "GBP": 0.79,
                "EUR": 0.92,
                "INR": 83.0,
                "BRL": 4.97,
                "JPY": 149.0,
            }

    async def convert(self, amount: float, from_currency: str, to_currency: str = "USD") -> float:
        """Convert an amount between currencies."""
        if from_currency == to_currency:
            return amount
        rates = await self.get_rates(to_currency)
        from_rate = rates.get(from_currency)
        if from_rate is None or from_rate == 0:
            logger.warning(f"No rate for {from_currency}, returning original amount")
            return amount
        return amount / from_rate


fx_client = FXClient()
