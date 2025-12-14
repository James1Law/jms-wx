"""Open-Meteo geocoding API client."""

from typing import Any

import httpx

from jms_wx.models import Location

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


class GeocodingError(Exception):
    """Raised when geocoding fails."""
    pass


class GeocodingClient:
    """Client for searching locations using Open-Meteo geocoding API."""

    def __init__(self, timeout: float = 10.0):
        self.timeout = timeout

    async def search(self, query: str, limit: int = 5) -> list[Location]:
        """
        Search for locations matching a query.

        Args:
            query: The search query (city name).
            limit: Maximum number of results to return.

        Returns:
            List of matching locations.

        Raises:
            GeocodingError: If the search fails.
        """
        if not query or not query.strip():
            return []

        params = {
            "name": query.strip(),
            "count": limit,
            "language": "en",
            "format": "json",
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(GEOCODING_URL, params=params)
                response.raise_for_status()
                data = response.json()
        except httpx.TimeoutException:
            raise GeocodingError("Search timed out - please try again")
        except httpx.HTTPStatusError as e:
            raise GeocodingError(f"API error: {e.response.status_code}")
        except httpx.RequestError as e:
            raise GeocodingError(f"Network error: {e}")

        return self._parse_results(data)

    def _parse_results(self, data: dict[str, Any]) -> list[Location]:
        """Parse geocoding API response into Location objects."""
        results = data.get("results", [])
        locations = []

        for item in results:
            locations.append(Location(
                name=item["name"],
                country=item.get("country", "Unknown"),
                latitude=item["latitude"],
                longitude=item["longitude"],
                timezone=item.get("timezone", "auto"),
                admin1=item.get("admin1"),  # State/province
            ))

        return locations


async def get_location_by_coords(
    latitude: float,
    longitude: float,
    timeout: float = 10.0
) -> Location | None:
    """
    Get a location name from coordinates (reverse geocoding).

    Note: Open-Meteo doesn't have reverse geocoding, so we create
    a basic location with the coordinates.

    Args:
        latitude: The latitude.
        longitude: The longitude.
        timeout: Request timeout.

    Returns:
        A Location object, or None if lookup fails.
    """
    # Open-Meteo doesn't support reverse geocoding, so we just
    # create a location with the coordinates
    return Location(
        name="Current Location",
        country="",
        latitude=latitude,
        longitude=longitude,
        timezone="auto",
    )
