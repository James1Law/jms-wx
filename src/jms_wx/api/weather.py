"""Open-Meteo weather API client."""

from datetime import datetime
from typing import Any

import httpx

from jms_wx.models import (
    CurrentWeather,
    DailyForecast,
    HourlyForecast,
    Location,
    WeatherCode,
    WeatherData,
)

BASE_URL = "https://api.open-meteo.com/v1/forecast"


class WeatherAPIError(Exception):
    """Raised when the weather API request fails."""
    pass


class WeatherClient:
    """Client for fetching weather data from Open-Meteo."""

    def __init__(self, timeout: float = 10.0):
        self.timeout = timeout

    async def get_weather(self, location: Location) -> WeatherData:
        """
        Fetch weather data for a location.

        Args:
            location: The location to get weather for.

        Returns:
            Complete weather data including current, hourly, and daily forecasts.

        Raises:
            WeatherAPIError: If the API request fails.
        """
        params = {
            "latitude": location.latitude,
            "longitude": location.longitude,
            "timezone": location.timezone,
            "current": ",".join([
                "temperature_2m",
                "relative_humidity_2m",
                "apparent_temperature",
                "precipitation",
                "rain",
                "weather_code",
                "wind_speed_10m",
                "wind_gusts_10m",
            ]),
            "hourly": ",".join([
                "temperature_2m",
                "precipitation_probability",
                "precipitation",
                "weather_code",
            ]),
            "daily": ",".join([
                "weather_code",
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_sum",
                "precipitation_probability_max",
            ]),
            "forecast_days": 7,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(BASE_URL, params=params)
                response.raise_for_status()
                data = response.json()
        except httpx.TimeoutException:
            raise WeatherAPIError("Request timed out - please try again")
        except httpx.HTTPStatusError as e:
            raise WeatherAPIError(f"API error: {e.response.status_code}")
        except httpx.RequestError as e:
            raise WeatherAPIError(f"Network error: {e}")

        return self._parse_response(data, location)

    def _parse_response(self, data: dict[str, Any], location: Location) -> WeatherData:
        """Parse the API response into WeatherData."""
        current = self._parse_current(data["current"])
        hourly = self._parse_hourly(data["hourly"])
        daily = self._parse_daily(data["daily"])

        return WeatherData(
            location=location,
            current=current,
            hourly=hourly,
            daily=daily,
            fetched_at=datetime.now(),
        )

    def _parse_current(self, data: dict[str, Any]) -> CurrentWeather:
        """Parse current weather data."""
        return CurrentWeather(
            temperature=data["temperature_2m"],
            apparent_temperature=data["apparent_temperature"],
            humidity=data["relative_humidity_2m"],
            weather_code=WeatherCode(data["weather_code"]),
            wind_speed=data["wind_speed_10m"],
            wind_gusts=data["wind_gusts_10m"],
            precipitation=data["precipitation"],
            timestamp=datetime.fromisoformat(data["time"]),
        )

    def _parse_hourly(self, data: dict[str, Any]) -> list[HourlyForecast]:
        """Parse hourly forecast data."""
        forecasts = []
        times = data["time"]
        temps = data["temperature_2m"]
        precip_probs = data["precipitation_probability"]
        precips = data["precipitation"]
        codes = data["weather_code"]

        # Only take next 24 hours
        for i in range(min(24, len(times))):
            weather_code = None
            if codes[i] is not None:
                try:
                    weather_code = WeatherCode(codes[i])
                except ValueError:
                    pass

            forecasts.append(HourlyForecast(
                timestamp=datetime.fromisoformat(times[i]),
                temperature=temps[i],
                precipitation_probability=precip_probs[i] or 0,
                precipitation=precips[i] or 0.0,
                weather_code=weather_code,
            ))

        return forecasts

    def _parse_daily(self, data: dict[str, Any]) -> list[DailyForecast]:
        """Parse daily forecast data."""
        forecasts = []
        dates = data["time"]
        maxs = data["temperature_2m_max"]
        mins = data["temperature_2m_min"]
        codes = data["weather_code"]
        precip_sums = data.get("precipitation_sum", [0] * len(dates))
        precip_probs = data.get("precipitation_probability_max", [0] * len(dates))

        for i in range(len(dates)):
            forecasts.append(DailyForecast(
                date=datetime.fromisoformat(dates[i]),
                temperature_max=maxs[i],
                temperature_min=mins[i],
                weather_code=WeatherCode(codes[i]),
                precipitation_sum=precip_sums[i] or 0.0,
                precipitation_probability_max=precip_probs[i] or 0,
            ))

        return forecasts
