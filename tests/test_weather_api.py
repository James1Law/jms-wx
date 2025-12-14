"""Tests for the weather API client."""

import pytest
from unittest.mock import AsyncMock, patch
from datetime import datetime

from jms_wx.api import WeatherClient, WeatherAPIError, GeocodingClient, GeocodingError
from jms_wx.models import Location, WeatherCode


# Sample API responses
SAMPLE_WEATHER_RESPONSE = {
    "current": {
        "time": "2024-01-15T12:00",
        "temperature_2m": 8.5,
        "relative_humidity_2m": 75,
        "apparent_temperature": 5.2,
        "precipitation": 0.0,
        "rain": 0.0,
        "weather_code": 3,
        "wind_speed_10m": 15.5,
        "wind_gusts_10m": 25.0,
    },
    "hourly": {
        "time": ["2024-01-15T12:00", "2024-01-15T13:00", "2024-01-15T14:00"],
        "temperature_2m": [8.5, 9.0, 9.5],
        "precipitation_probability": [10, 20, 30],
        "precipitation": [0.0, 0.0, 0.1],
        "weather_code": [3, 3, 61],
    },
    "daily": {
        "time": ["2024-01-15", "2024-01-16"],
        "weather_code": [3, 61],
        "temperature_2m_max": [10.0, 8.0],
        "temperature_2m_min": [5.0, 4.0],
        "precipitation_sum": [0.0, 5.5],
        "precipitation_probability_max": [20, 80],
    },
}

SAMPLE_GEOCODING_RESPONSE = {
    "results": [
        {
            "name": "London",
            "country": "United Kingdom",
            "latitude": 51.5074,
            "longitude": -0.1278,
            "timezone": "Europe/London",
            "admin1": "England",
        },
        {
            "name": "London",
            "country": "Canada",
            "latitude": 42.9849,
            "longitude": -81.2453,
            "timezone": "America/Toronto",
            "admin1": "Ontario",
        },
    ]
}


@pytest.fixture
def sample_location() -> Location:
    """Create a sample location for testing."""
    return Location(
        name="London",
        country="United Kingdom",
        latitude=51.5074,
        longitude=-0.1278,
        timezone="Europe/London",
    )


class TestWeatherClient:
    """Tests for WeatherClient."""

    @pytest.mark.asyncio
    async def test_get_weather_success(self, sample_location: Location):
        """Test successful weather fetch."""
        client = WeatherClient()

        mock_response = AsyncMock()
        mock_response.json.return_value = SAMPLE_WEATHER_RESPONSE
        mock_response.raise_for_status = lambda: None

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )

            weather = await client.get_weather(sample_location)

        assert weather.location == sample_location
        assert weather.current.temperature == 8.5
        assert weather.current.weather_code == WeatherCode.OVERCAST
        assert len(weather.hourly) == 3
        assert len(weather.daily) == 2

    @pytest.mark.asyncio
    async def test_get_weather_timeout(self, sample_location: Location):
        """Test timeout handling."""
        import httpx

        client = WeatherClient()

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                side_effect=httpx.TimeoutException("timeout")
            )

            with pytest.raises(WeatherAPIError, match="timed out"):
                await client.get_weather(sample_location)

    @pytest.mark.asyncio
    async def test_get_weather_network_error(self, sample_location: Location):
        """Test network error handling."""
        import httpx

        client = WeatherClient()

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                side_effect=httpx.RequestError("connection failed")
            )

            with pytest.raises(WeatherAPIError, match="Network error"):
                await client.get_weather(sample_location)


class TestGeocodingClient:
    """Tests for GeocodingClient."""

    @pytest.mark.asyncio
    async def test_search_success(self):
        """Test successful location search."""
        client = GeocodingClient()

        mock_response = AsyncMock()
        mock_response.json.return_value = SAMPLE_GEOCODING_RESPONSE
        mock_response.raise_for_status = lambda: None

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )

            results = await client.search("London")

        assert len(results) == 2
        assert results[0].name == "London"
        assert results[0].country == "United Kingdom"
        assert results[1].country == "Canada"

    @pytest.mark.asyncio
    async def test_search_empty_query(self):
        """Test that empty query returns empty list."""
        client = GeocodingClient()
        results = await client.search("")
        assert results == []

        results = await client.search("   ")
        assert results == []

    @pytest.mark.asyncio
    async def test_search_no_results(self):
        """Test search with no results."""
        client = GeocodingClient()

        mock_response = AsyncMock()
        mock_response.json.return_value = {}
        mock_response.raise_for_status = lambda: None

        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )

            results = await client.search("xyznonexistent")

        assert results == []


class TestWeatherCode:
    """Tests for WeatherCode enum."""

    def test_emoji(self):
        """Test weather code emoji mapping."""
        assert WeatherCode.CLEAR_SKY.emoji == "☀️"
        assert WeatherCode.RAIN_HEAVY.emoji == "🌧️"
        assert WeatherCode.THUNDERSTORM.emoji == "⛈️"

    def test_description(self):
        """Test weather code descriptions."""
        assert WeatherCode.CLEAR_SKY.description == "Clear sky"
        assert WeatherCode.RAIN_HEAVY.description == "Heavy rain"

    def test_is_rainy(self):
        """Test rain detection."""
        assert WeatherCode.RAIN_HEAVY.is_rainy is True
        assert WeatherCode.CLEAR_SKY.is_rainy is False
        assert WeatherCode.SNOW_HEAVY.is_rainy is False

    def test_is_snowy(self):
        """Test snow detection."""
        assert WeatherCode.SNOW_HEAVY.is_snowy is True
        assert WeatherCode.CLEAR_SKY.is_snowy is False
        assert WeatherCode.RAIN_HEAVY.is_snowy is False

    def test_is_stormy(self):
        """Test storm detection."""
        assert WeatherCode.THUNDERSTORM.is_stormy is True
        assert WeatherCode.CLEAR_SKY.is_stormy is False


class TestLocation:
    """Tests for Location model."""

    def test_display_name_with_admin(self):
        """Test display name with state/province."""
        loc = Location(
            name="London",
            country="Canada",
            latitude=42.98,
            longitude=-81.24,
            admin1="Ontario",
        )
        assert loc.display_name == "London, Ontario, Canada"

    def test_display_name_without_admin(self):
        """Test display name without state/province."""
        loc = Location(
            name="London",
            country="United Kingdom",
            latitude=51.5,
            longitude=-0.12,
        )
        assert loc.display_name == "London, United Kingdom"
