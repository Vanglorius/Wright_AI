"""Amadeus Flight API client for fare data retrieval."""

import hashlib
import json
import logging
from datetime import datetime

import httpx

from faregenie.app.config import settings

logger = logging.getLogger(__name__)

# Markets for geo-pricing analysis (Module 3)
GEO_PRICING_MARKETS = [
    {"market": "US", "currency": "USD"},
    {"market": "GB", "currency": "GBP"},
    {"market": "DE", "currency": "EUR"},
    {"market": "IN", "currency": "INR"},
    {"market": "BR", "currency": "BRL"},
    {"market": "JP", "currency": "JPY"},
]


class AmadeusClient:
    """Wrapper around the Amadeus Self-Service API."""

    BASE_URL_TEST = "https://test.api.amadeus.com"
    BASE_URL_PROD = "https://api.amadeus.com"

    def __init__(self) -> None:
        self.client_id = settings.amadeus_client_id
        self.client_secret = settings.amadeus_client_secret
        self.base_url = self.BASE_URL_PROD if settings.amadeus_env == "production" else self.BASE_URL_TEST
        self._access_token: str | None = None
        self._token_expires_at: datetime | None = None

    async def _get_token(self, http_client: httpx.AsyncClient) -> str:
        """Obtain or refresh the Amadeus OAuth2 access token."""
        if self._access_token and self._token_expires_at and datetime.now() < self._token_expires_at:
            return self._access_token

        response = await http_client.post(
            f"{self.base_url}/v1/security/oauth2/token",
            data={
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
            },
        )
        response.raise_for_status()
        data = response.json()
        self._access_token = data["access_token"]
        self._token_expires_at = datetime.now()
        return self._access_token

    async def _request(
        self, http_client: httpx.AsyncClient, method: str, path: str, **kwargs
    ) -> dict:
        """Make an authenticated request to Amadeus API."""
        token = await self._get_token(http_client)
        headers = {"Authorization": f"Bearer {token}"}
        response = await http_client.request(
            method, f"{self.base_url}{path}", headers=headers, **kwargs
        )
        response.raise_for_status()
        return response.json()

    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None = None,
        adults: int = 1,
        cabin_class: str = "ECONOMY",
        market: str = "US",
        currency: str = "USD",
        max_results: int = 10,
    ) -> dict:
        """Search for flight offers using Amadeus Flight Offers Search API.

        Args:
            origin: Origin airport IATA code.
            destination: Destination airport IATA code.
            departure_date: Departure date (YYYY-MM-DD).
            return_date: Optional return date for round trips.
            adults: Number of adult passengers.
            cabin_class: Cabin class (ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST).
            market: Point of sale market code.
            currency: Currency code for pricing.
            max_results: Maximum number of offers to return.

        Returns:
            Amadeus API response with flight offers.
        """
        params = {
            "originLocationCode": origin,
            "destinationLocationCode": destination,
            "departureDate": departure_date,
            "adults": adults,
            "travelClass": cabin_class.upper(),
            "currencyCode": currency,
            "max": max_results,
        }
        if return_date:
            params["returnDate"] = return_date

        async with httpx.AsyncClient(timeout=30.0) as client:
            return await self._request(
                client, "GET", "/v2/shopping/flight-offers", params=params
            )

    async def search_flights_multi_market(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None = None,
        adults: int = 1,
        cabin_class: str = "ECONOMY",
    ) -> list[dict]:
        """Query the same route across multiple markets for geo-pricing analysis.

        Returns a list of results, one per market.
        """
        results = []
        async with httpx.AsyncClient(timeout=30.0) as client:
            for market_info in GEO_PRICING_MARKETS:
                try:
                    token = await self._get_token(client)
                    params = {
                        "originLocationCode": origin,
                        "destinationLocationCode": destination,
                        "departureDate": departure_date,
                        "adults": adults,
                        "travelClass": cabin_class.upper(),
                        "currencyCode": market_info["currency"],
                        "max": 5,
                    }
                    if return_date:
                        params["returnDate"] = return_date

                    response = await client.get(
                        f"{self.base_url}/v2/shopping/flight-offers",
                        params=params,
                        headers={"Authorization": f"Bearer {token}"},
                    )
                    response.raise_for_status()
                    data = response.json()
                    results.append({
                        "market": market_info["market"],
                        "currency": market_info["currency"],
                        "data": data,
                    })
                except Exception as e:
                    logger.warning(f"Geo-pricing query failed for market {market_info['market']}: {e}")
                    results.append({
                        "market": market_info["market"],
                        "currency": market_info["currency"],
                        "data": None,
                        "error": str(e),
                    })
        return results

    async def get_nearby_airports(
        self, latitude: float, longitude: float, radius: int = 80
    ) -> dict:
        """Find nearby airports within a radius (in km)."""
        async with httpx.AsyncClient(timeout=15.0) as client:
            return await self._request(
                client,
                "GET",
                "/v1/reference-data/locations/airports",
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "radius": radius,
                    "sort": "distance",
                },
            )

    async def confirm_price(self, flight_offer: dict) -> dict:
        """Confirm pricing and get detailed fare rules for a flight offer."""
        async with httpx.AsyncClient(timeout=15.0) as client:
            return await self._request(
                client,
                "POST",
                "/v1/shopping/flight-offers/pricing",
                json={"data": {"type": "flight-offers-pricing", "flightOffers": [flight_offer]}},
            )

    @staticmethod
    def compute_route_hash(
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None,
        cabin_class: str,
        passengers: int,
    ) -> str:
        """Compute a deterministic hash for cache keying."""
        key = f"{origin}:{destination}:{departure_date}:{return_date}:{cabin_class}:{passengers}"
        return hashlib.sha256(key.encode()).hexdigest()


amadeus_client = AmadeusClient()
