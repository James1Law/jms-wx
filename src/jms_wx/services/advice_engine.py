"""Advice engine - generates contextual, human-friendly weather advice."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

from jms_wx.models import WeatherData, WeatherCode


class Severity(Enum):
    """Advice severity level."""
    CRITICAL = "critical"  # Storms, ice, dangerous conditions
    NORMAL = "normal"      # Everyday tips


class Category(Enum):
    """Advice category for grouping."""
    WARNING = "warning"      # Critical safety warnings
    CLOTHING = "clothing"    # What to wear
    ACCESSORIES = "accessories"  # Umbrella, sunglasses, etc.
    COMFORT = "comfort"      # Feels-like explanations
    PLANNING = "planning"    # Time-based advice for later


@dataclass
class Advice:
    """A single piece of weather advice."""
    message: str
    severity: Severity
    category: Category
    priority: int = 0  # Higher = more important, shown first

    @property
    def is_critical(self) -> bool:
        return self.severity == Severity.CRITICAL


class AdviceEngine:
    """Generates contextual weather advice from weather data."""

    def __init__(self):
        # Temperature thresholds (Celsius)
        self.cold_threshold = 5
        self.chilly_threshold = 10
        self.mild_threshold = 15
        self.warm_threshold = 20
        self.hot_threshold = 28

        # Wind thresholds (km/h)
        self.breezy_threshold = 20
        self.windy_threshold = 35
        self.very_windy_threshold = 50

        # Rain probability threshold (%)
        self.rain_likely_threshold = 50

    def get_advice(self, weather: WeatherData) -> list[Advice]:
        """
        Generate all relevant advice for the given weather.

        Args:
            weather: Complete weather data including forecasts.

        Returns:
            List of advice sorted by priority (highest first).
        """
        advice_list: list[Advice] = []

        # Critical warnings first
        advice_list.extend(self._get_critical_warnings(weather))

        # Regular advice
        advice_list.extend(self._get_temperature_advice(weather))
        advice_list.extend(self._get_rain_advice(weather))
        advice_list.extend(self._get_wind_advice(weather))
        advice_list.extend(self._get_comfort_advice(weather))
        advice_list.extend(self._get_planning_advice(weather))

        # Sort by priority (highest first)
        advice_list.sort(key=lambda a: a.priority, reverse=True)

        return advice_list

    def _get_critical_warnings(self, weather: WeatherData) -> list[Advice]:
        """Generate critical safety warnings."""
        advice = []
        current = weather.current

        # Thunderstorm warning
        if current.weather_code.is_stormy:
            advice.append(Advice(
                message="Thunderstorm in progress - stay indoors if possible",
                severity=Severity.CRITICAL,
                category=Category.WARNING,
                priority=100,
            ))

        # Check for incoming storms in next few hours
        for hour in weather.hourly[:6]:
            if hour.weather_code and hour.weather_code.is_stormy:
                time_str = hour.timestamp.strftime("%-I%p").lower()
                advice.append(Advice(
                    message=f"Thunderstorm expected around {time_str} - plan to be indoors",
                    severity=Severity.CRITICAL,
                    category=Category.WARNING,
                    priority=95,
                ))
                break

        # Heavy snow warning
        if current.weather_code in (WeatherCode.SNOW_HEAVY, WeatherCode.SNOW_SHOWERS_HEAVY):
            advice.append(Advice(
                message="Heavy snow - travel may be difficult",
                severity=Severity.CRITICAL,
                category=Category.WARNING,
                priority=90,
            ))
        elif current.weather_code.is_snowy:
            advice.append(Advice(
                message="It's snowing - roads and paths may be slippery",
                severity=Severity.CRITICAL,
                category=Category.WARNING,
                priority=85,
            ))

        # Freezing conditions
        if current.temperature <= 0:
            advice.append(Advice(
                message="Below freezing - watch out for ice",
                severity=Severity.CRITICAL,
                category=Category.WARNING,
                priority=88,
            ))

        # Freezing rain (very dangerous)
        if current.weather_code in (WeatherCode.FREEZING_RAIN_LIGHT, WeatherCode.FREEZING_RAIN_HEAVY):
            advice.append(Advice(
                message="Freezing rain - extremely slippery conditions",
                severity=Severity.CRITICAL,
                category=Category.WARNING,
                priority=98,
            ))

        # Very high winds
        if current.wind_gusts >= 70:
            advice.append(Advice(
                message="Dangerous wind gusts - avoid being outside if possible",
                severity=Severity.CRITICAL,
                category=Category.WARNING,
                priority=92,
            ))

        return advice

    def _get_temperature_advice(self, weather: WeatherData) -> list[Advice]:
        """Generate clothing advice based on temperature."""
        advice = []
        temp = weather.current.apparent_temperature  # Use feels-like

        if temp <= self.cold_threshold:
            advice.append(Advice(
                message="Bundle up - it's properly cold out there",
                severity=Severity.NORMAL,
                category=Category.CLOTHING,
                priority=60,
            ))
            advice.append(Advice(
                message="Gloves and a warm hat are a good idea",
                severity=Severity.NORMAL,
                category=Category.ACCESSORIES,
                priority=55,
            ))
        elif temp <= self.chilly_threshold:
            advice.append(Advice(
                message="Grab a warm jacket before heading out",
                severity=Severity.NORMAL,
                category=Category.CLOTHING,
                priority=50,
            ))
        elif temp <= self.mild_threshold:
            advice.append(Advice(
                message="A light jacket should do the trick",
                severity=Severity.NORMAL,
                category=Category.CLOTHING,
                priority=40,
            ))
        elif temp >= self.hot_threshold:
            advice.append(Advice(
                message="It's hot - stay hydrated and find some shade",
                severity=Severity.NORMAL,
                category=Category.COMFORT,
                priority=55,
            ))
            advice.append(Advice(
                message="Light, loose clothing recommended",
                severity=Severity.NORMAL,
                category=Category.CLOTHING,
                priority=45,
            ))
        elif temp >= self.warm_threshold:
            advice.append(Advice(
                message="Nice and warm - t-shirt weather!",
                severity=Severity.NORMAL,
                category=Category.CLOTHING,
                priority=30,
            ))

        return advice

    def _get_rain_advice(self, weather: WeatherData) -> list[Advice]:
        """Generate advice related to rain."""
        advice = []
        current = weather.current

        # Currently raining
        if current.weather_code.is_rainy:
            if current.weather_code in (WeatherCode.RAIN_HEAVY, WeatherCode.RAIN_SHOWERS_VIOLENT):
                advice.append(Advice(
                    message="Heavy rain - you'll want a proper waterproof",
                    severity=Severity.NORMAL,
                    category=Category.ACCESSORIES,
                    priority=70,
                ))
            else:
                advice.append(Advice(
                    message="It's raining - grab an umbrella",
                    severity=Severity.NORMAL,
                    category=Category.ACCESSORIES,
                    priority=65,
                ))
            return advice

        # Check if rain is coming
        rain_hour = self._find_rain_in_forecast(weather)
        if rain_hour:
            time_str = rain_hour.timestamp.strftime("%-I%p").lower()
            advice.append(Advice(
                message=f"Take an umbrella - rain expected around {time_str}",
                severity=Severity.NORMAL,
                category=Category.ACCESSORIES,
                priority=60,
            ))

        return advice

    def _get_wind_advice(self, weather: WeatherData) -> list[Advice]:
        """Generate advice related to wind."""
        advice = []
        wind = weather.current.wind_speed
        gusts = weather.current.wind_gusts

        # Use gusts if significantly higher than sustained wind
        effective_wind = max(wind, gusts * 0.7)

        if effective_wind >= self.very_windy_threshold:
            advice.append(Advice(
                message="Very windy - not great for outdoor activities",
                severity=Severity.NORMAL,
                category=Category.COMFORT,
                priority=65,
            ))
        elif effective_wind >= self.windy_threshold:
            advice.append(Advice(
                message="It's blustery out there - hold onto your hat!",
                severity=Severity.NORMAL,
                category=Category.COMFORT,
                priority=50,
            ))
        elif effective_wind >= self.breezy_threshold:
            # Only mention breeze if it makes it feel colder
            if weather.current.temperature - weather.current.apparent_temperature > 2:
                advice.append(Advice(
                    message="There's a breeze - might feel cooler than expected",
                    severity=Severity.NORMAL,
                    category=Category.COMFORT,
                    priority=35,
                ))

        return advice

    def _get_comfort_advice(self, weather: WeatherData) -> list[Advice]:
        """Generate comfort-related advice (feels-like, humidity, etc.)."""
        advice = []
        current = weather.current

        # Significant feels-like difference
        temp_diff = abs(current.temperature - current.apparent_temperature)
        if temp_diff >= 3:
            if current.apparent_temperature < current.temperature:
                advice.append(Advice(
                    message=f"It's {current.temperature:.0f}°C but feels like {current.apparent_temperature:.0f}°C in the wind",
                    severity=Severity.NORMAL,
                    category=Category.COMFORT,
                    priority=45,
                ))
            else:
                advice.append(Advice(
                    message=f"It's {current.temperature:.0f}°C but feels like {current.apparent_temperature:.0f}°C with the humidity",
                    severity=Severity.NORMAL,
                    category=Category.COMFORT,
                    priority=45,
                ))

        # Foggy conditions
        if current.weather_code.is_foggy:
            advice.append(Advice(
                message="Foggy conditions - visibility is reduced",
                severity=Severity.NORMAL,
                category=Category.COMFORT,
                priority=50,
            ))

        # Clear and sunny
        if current.weather_code == WeatherCode.CLEAR_SKY and current.temperature >= self.warm_threshold:
            advice.append(Advice(
                message="Lovely sunny day - don't forget sunscreen",
                severity=Severity.NORMAL,
                category=Category.ACCESSORIES,
                priority=40,
            ))

        return advice

    def _get_planning_advice(self, weather: WeatherData) -> list[Advice]:
        """Generate advice for planning ahead (weather changes coming)."""
        advice = []
        now = datetime.now()

        # Check for significant temperature drop later
        if weather.hourly:
            current_temp = weather.current.temperature
            for hour in weather.hourly[3:8]:  # Look 3-8 hours ahead
                if hour.temperature <= current_temp - 5:
                    time_str = hour.timestamp.strftime("%-I%p").lower()
                    advice.append(Advice(
                        message=f"Temperature dropping later - bring an extra layer for this evening",
                        severity=Severity.NORMAL,
                        category=Category.PLANNING,
                        priority=40,
                    ))
                    break

        # Check if it's nice now but rain coming (BBQ scenario)
        if not weather.current.weather_code.is_rainy:
            for hour in weather.hourly[2:6]:  # 2-6 hours ahead
                if hour.precipitation_probability >= 70:
                    time_str = hour.timestamp.strftime("%-I%p").lower()
                    advice.append(Advice(
                        message=f"Nice now, but rain likely around {time_str} - plan outdoor activities accordingly",
                        severity=Severity.NORMAL,
                        category=Category.PLANNING,
                        priority=45,
                    ))
                    break

        # Check tomorrow's weather for significant change
        if len(weather.daily) >= 2:
            today = weather.daily[0]
            tomorrow = weather.daily[1]

            # Much colder tomorrow
            if tomorrow.temperature_max <= today.temperature_max - 8:
                advice.append(Advice(
                    message="Heads up - tomorrow will be noticeably colder",
                    severity=Severity.NORMAL,
                    category=Category.PLANNING,
                    priority=35,
                ))

            # Rain tomorrow
            if tomorrow.precipitation_probability_max >= 70 and today.precipitation_probability_max < 40:
                advice.append(Advice(
                    message="Tomorrow looks wet - enjoy the dry weather today",
                    severity=Severity.NORMAL,
                    category=Category.PLANNING,
                    priority=30,
                ))

        return advice

    def _find_rain_in_forecast(self, weather: WeatherData) -> "HourlyForecast | None":
        """Find the first hour with likely rain in the next 8 hours."""
        from jms_wx.models import HourlyForecast

        for hour in weather.hourly[:8]:
            if hour.precipitation_probability >= self.rain_likely_threshold:
                return hour
            if hour.weather_code and hour.weather_code.is_rainy:
                return hour
        return None
