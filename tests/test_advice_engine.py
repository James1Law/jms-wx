"""Tests for the advice engine."""

import pytest
from datetime import datetime, timedelta

from jms_wx.services import AdviceEngine, Severity, Category
from jms_wx.models import (
    WeatherData,
    CurrentWeather,
    HourlyForecast,
    DailyForecast,
    Location,
    WeatherCode,
)


@pytest.fixture
def sample_location() -> Location:
    """Create a sample location."""
    return Location(
        name="London",
        country="United Kingdom",
        latitude=51.5,
        longitude=-0.1,
    )


@pytest.fixture
def base_current() -> CurrentWeather:
    """Create a base current weather object."""
    return CurrentWeather(
        temperature=15.0,
        apparent_temperature=15.0,
        humidity=60,
        weather_code=WeatherCode.PARTLY_CLOUDY,
        wind_speed=10.0,
        wind_gusts=15.0,
        precipitation=0.0,
        timestamp=datetime.now(),
    )


def make_weather(
    location: Location,
    current: CurrentWeather,
    hourly: list[HourlyForecast] | None = None,
    daily: list[DailyForecast] | None = None,
) -> WeatherData:
    """Helper to create WeatherData with defaults."""
    now = datetime.now()

    if hourly is None:
        hourly = [
            HourlyForecast(
                timestamp=now + timedelta(hours=i),
                temperature=current.temperature,
                precipitation_probability=0,
                precipitation=0.0,
                weather_code=current.weather_code,
            )
            for i in range(24)
        ]

    if daily is None:
        daily = [
            DailyForecast(
                date=now + timedelta(days=i),
                temperature_max=current.temperature + 3,
                temperature_min=current.temperature - 3,
                weather_code=current.weather_code,
            )
            for i in range(7)
        ]

    return WeatherData(
        location=location,
        current=current,
        hourly=hourly,
        daily=daily,
        fetched_at=now,
    )


class TestCriticalWarnings:
    """Tests for critical safety warnings."""

    def test_thunderstorm_warning(self, sample_location, base_current):
        """Test that thunderstorms generate critical warnings."""
        base_current.weather_code = WeatherCode.THUNDERSTORM
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        critical = [a for a in advice if a.is_critical]
        assert len(critical) >= 1
        assert any("thunderstorm" in a.message.lower() for a in critical)

    def test_freezing_conditions_warning(self, sample_location, base_current):
        """Test that freezing temperatures generate warnings."""
        base_current.temperature = -2.0
        base_current.apparent_temperature = -5.0
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        critical = [a for a in advice if a.is_critical]
        assert any("ice" in a.message.lower() or "freezing" in a.message.lower() for a in critical)

    def test_heavy_snow_warning(self, sample_location, base_current):
        """Test that heavy snow generates warnings."""
        base_current.weather_code = WeatherCode.SNOW_HEAVY
        base_current.temperature = -1.0
        base_current.apparent_temperature = -3.0
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        critical = [a for a in advice if a.is_critical]
        assert any("snow" in a.message.lower() for a in critical)

    def test_dangerous_wind_warning(self, sample_location, base_current):
        """Test that very high wind gusts generate warnings."""
        base_current.wind_gusts = 75.0
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        critical = [a for a in advice if a.is_critical]
        assert any("wind" in a.message.lower() for a in critical)


class TestTemperatureAdvice:
    """Tests for temperature-based clothing advice."""

    def test_cold_weather_advice(self, sample_location, base_current):
        """Test advice for cold weather."""
        base_current.temperature = 2.0
        base_current.apparent_temperature = 0.0
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        messages = [a.message.lower() for a in advice]
        assert any("bundle" in m or "cold" in m for m in messages)
        assert any("gloves" in m or "hat" in m for m in messages)

    def test_chilly_weather_advice(self, sample_location, base_current):
        """Test advice for chilly weather."""
        base_current.temperature = 8.0
        base_current.apparent_temperature = 7.0
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        messages = [a.message.lower() for a in advice]
        assert any("jacket" in m for m in messages)

    def test_hot_weather_advice(self, sample_location, base_current):
        """Test advice for hot weather."""
        base_current.temperature = 32.0
        base_current.apparent_temperature = 34.0
        base_current.weather_code = WeatherCode.CLEAR_SKY
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        messages = [a.message.lower() for a in advice]
        assert any("hot" in m or "hydrat" in m for m in messages)


class TestRainAdvice:
    """Tests for rain-related advice."""

    def test_current_rain_advice(self, sample_location, base_current):
        """Test advice when it's currently raining."""
        base_current.weather_code = WeatherCode.RAIN_MODERATE
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        messages = [a.message.lower() for a in advice]
        assert any("umbrella" in m or "rain" in m for m in messages)

    def test_rain_forecast_advice(self, sample_location, base_current):
        """Test advice when rain is forecast."""
        now = datetime.now()
        hourly = [
            HourlyForecast(
                timestamp=now + timedelta(hours=i),
                temperature=15.0,
                precipitation_probability=20 if i < 3 else 70,
                precipitation=0.0 if i < 3 else 2.0,
                weather_code=WeatherCode.PARTLY_CLOUDY if i < 3 else WeatherCode.RAIN_MODERATE,
            )
            for i in range(24)
        ]
        weather = make_weather(sample_location, base_current, hourly=hourly)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        messages = [a.message.lower() for a in advice]
        assert any("umbrella" in m for m in messages)


class TestWindAdvice:
    """Tests for wind-related advice."""

    def test_windy_conditions_advice(self, sample_location, base_current):
        """Test advice for windy conditions."""
        base_current.wind_speed = 40.0
        base_current.wind_gusts = 55.0
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        messages = [a.message.lower() for a in advice]
        assert any("wind" in m or "blustery" in m for m in messages)

    def test_wind_chill_advice(self, sample_location, base_current):
        """Test advice when wind makes it feel colder."""
        base_current.temperature = 12.0
        base_current.apparent_temperature = 8.0
        base_current.wind_speed = 25.0
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        messages = [a.message.lower() for a in advice]
        assert any("feels like" in m or "breeze" in m for m in messages)


class TestPlanningAdvice:
    """Tests for planning/time-based advice."""

    def test_temperature_drop_advice(self, sample_location, base_current):
        """Test advice when temperature will drop significantly."""
        now = datetime.now()
        base_current.temperature = 18.0
        base_current.apparent_temperature = 18.0

        hourly = [
            HourlyForecast(
                timestamp=now + timedelta(hours=i),
                temperature=18.0 - (i * 1.5) if i > 2 else 18.0,
                precipitation_probability=0,
                precipitation=0.0,
                weather_code=WeatherCode.PARTLY_CLOUDY,
            )
            for i in range(24)
        ]
        weather = make_weather(sample_location, base_current, hourly=hourly)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        messages = [a.message.lower() for a in advice]
        assert any("dropping" in m or "layer" in m or "evening" in m for m in messages)


class TestAdvicePriority:
    """Tests for advice priority ordering."""

    def test_critical_warnings_first(self, sample_location, base_current):
        """Test that critical warnings appear before normal advice."""
        base_current.weather_code = WeatherCode.THUNDERSTORM
        base_current.temperature = 15.0
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        # First advice should be critical
        assert len(advice) > 0
        assert advice[0].is_critical

    def test_advice_sorted_by_priority(self, sample_location, base_current):
        """Test that advice is sorted by priority."""
        weather = make_weather(sample_location, base_current)

        engine = AdviceEngine()
        advice = engine.get_advice(weather)

        # Check priorities are descending
        priorities = [a.priority for a in advice]
        assert priorities == sorted(priorities, reverse=True)
