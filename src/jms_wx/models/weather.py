"""Weather data models."""

from dataclasses import dataclass
from datetime import datetime
from enum import IntEnum


class WeatherCode(IntEnum):
    """WMO Weather interpretation codes."""
    CLEAR_SKY = 0
    MAINLY_CLEAR = 1
    PARTLY_CLOUDY = 2
    OVERCAST = 3
    FOG = 45
    DEPOSITING_RIME_FOG = 48
    DRIZZLE_LIGHT = 51
    DRIZZLE_MODERATE = 53
    DRIZZLE_DENSE = 55
    FREEZING_DRIZZLE_LIGHT = 56
    FREEZING_DRIZZLE_DENSE = 57
    RAIN_SLIGHT = 61
    RAIN_MODERATE = 63
    RAIN_HEAVY = 65
    FREEZING_RAIN_LIGHT = 66
    FREEZING_RAIN_HEAVY = 67
    SNOW_SLIGHT = 71
    SNOW_MODERATE = 73
    SNOW_HEAVY = 75
    SNOW_GRAINS = 77
    RAIN_SHOWERS_SLIGHT = 80
    RAIN_SHOWERS_MODERATE = 81
    RAIN_SHOWERS_VIOLENT = 82
    SNOW_SHOWERS_SLIGHT = 85
    SNOW_SHOWERS_HEAVY = 86
    THUNDERSTORM = 95
    THUNDERSTORM_HAIL_SLIGHT = 96
    THUNDERSTORM_HAIL_HEAVY = 99

    @property
    def emoji(self) -> str:
        """Get weather emoji for this code."""
        emoji_map = {
            0: "☀️",      # Clear sky
            1: "🌤️",      # Mainly clear
            2: "⛅",      # Partly cloudy
            3: "☁️",      # Overcast
            45: "🌫️",     # Fog
            48: "🌫️",     # Depositing rime fog
            51: "🌦️",     # Drizzle light
            53: "🌦️",     # Drizzle moderate
            55: "🌧️",     # Drizzle dense
            56: "🌧️",     # Freezing drizzle light
            57: "🌧️",     # Freezing drizzle dense
            61: "🌧️",     # Rain slight
            63: "🌧️",     # Rain moderate
            65: "🌧️",     # Rain heavy
            66: "🌧️",     # Freezing rain light
            67: "🌧️",     # Freezing rain heavy
            71: "🌨️",     # Snow slight
            73: "🌨️",     # Snow moderate
            75: "❄️",      # Snow heavy
            77: "🌨️",     # Snow grains
            80: "🌦️",     # Rain showers slight
            81: "🌧️",     # Rain showers moderate
            82: "⛈️",      # Rain showers violent
            85: "🌨️",     # Snow showers slight
            86: "🌨️",     # Snow showers heavy
            95: "⛈️",      # Thunderstorm
            96: "⛈️",      # Thunderstorm with hail
            99: "⛈️",      # Thunderstorm with heavy hail
        }
        return emoji_map.get(self.value, "❓")

    @property
    def description(self) -> str:
        """Get human-readable description."""
        descriptions = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Foggy",
            48: "Foggy with rime",
            51: "Light drizzle",
            53: "Drizzle",
            55: "Heavy drizzle",
            56: "Light freezing drizzle",
            57: "Freezing drizzle",
            61: "Light rain",
            63: "Rain",
            65: "Heavy rain",
            66: "Light freezing rain",
            67: "Freezing rain",
            71: "Light snow",
            73: "Snow",
            75: "Heavy snow",
            77: "Snow grains",
            80: "Light rain showers",
            81: "Rain showers",
            82: "Heavy rain showers",
            85: "Light snow showers",
            86: "Heavy snow showers",
            95: "Thunderstorm",
            96: "Thunderstorm with hail",
            99: "Thunderstorm with heavy hail",
        }
        return descriptions.get(self.value, "Unknown")

    @property
    def is_rainy(self) -> bool:
        """Check if this weather code indicates rain."""
        return self.value in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82)

    @property
    def is_snowy(self) -> bool:
        """Check if this weather code indicates snow."""
        return self.value in (71, 73, 75, 77, 85, 86)

    @property
    def is_stormy(self) -> bool:
        """Check if this weather code indicates a storm."""
        return self.value in (95, 96, 99)

    @property
    def is_foggy(self) -> bool:
        """Check if this weather code indicates fog."""
        return self.value in (45, 48)


@dataclass
class Location:
    """A geographic location."""
    name: str
    country: str
    latitude: float
    longitude: float
    timezone: str = "auto"
    admin1: str | None = None  # State/province

    @property
    def display_name(self) -> str:
        """Get a formatted display name."""
        if self.admin1:
            return f"{self.name}, {self.admin1}, {self.country}"
        return f"{self.name}, {self.country}"


@dataclass
class CurrentWeather:
    """Current weather conditions."""
    temperature: float  # Celsius
    apparent_temperature: float  # "Feels like" in Celsius
    humidity: int  # Percentage
    weather_code: WeatherCode
    wind_speed: float  # km/h
    wind_gusts: float  # km/h
    precipitation: float  # mm
    timestamp: datetime

    @property
    def emoji(self) -> str:
        """Get weather emoji."""
        return self.weather_code.emoji

    @property
    def description(self) -> str:
        """Get weather description."""
        return self.weather_code.description


@dataclass
class HourlyForecast:
    """Hourly forecast data point."""
    timestamp: datetime
    temperature: float  # Celsius
    precipitation_probability: int  # Percentage
    precipitation: float  # mm
    weather_code: WeatherCode | None = None

    @property
    def emoji(self) -> str:
        """Get weather emoji."""
        if self.weather_code:
            return self.weather_code.emoji
        return "❓"


@dataclass
class DailyForecast:
    """Daily forecast data point."""
    date: datetime
    temperature_max: float  # Celsius
    temperature_min: float  # Celsius
    weather_code: WeatherCode
    precipitation_sum: float = 0.0  # mm
    precipitation_probability_max: int = 0  # Percentage

    @property
    def emoji(self) -> str:
        """Get weather emoji."""
        return self.weather_code.emoji

    @property
    def description(self) -> str:
        """Get weather description."""
        return self.weather_code.description


@dataclass
class WeatherData:
    """Complete weather data for a location."""
    location: Location
    current: CurrentWeather
    hourly: list[HourlyForecast]
    daily: list[DailyForecast]
    fetched_at: datetime
