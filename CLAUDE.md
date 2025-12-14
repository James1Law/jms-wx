# JMS Weather App - Development Guide

A desktop weather application focused on **actionable, contextual advice** rather than just raw weather data.

## Project Status: MVP Complete

### Completed Features
- [x] Project structure and configuration
- [x] Weather data models with WMO weather codes
- [x] Open-Meteo API integration (weather + geocoding)
- [x] Advice engine with contextual, friendly recommendations
- [x] PySide6 desktop UI with modern minimal styling
- [x] Location search with debounced auto-complete
- [x] Current weather display with emoji icons
- [x] 7-day forecast view
- [x] Settings persistence (remembers last location)
- [x] Manual refresh + auto-refresh (30 min)
- [x] Critical warnings styled differently (red border)

### Future Enhancements
- [ ] GPS location detection
- [ ] Hourly forecast view
- [ ] Weather notifications
- [ ] Multiple saved locations
- [ ] Dark mode theme
- [ ] Unit toggle (Celsius/Fahrenheit)

## Tech Stack

- **GUI**: PySide6 (Qt for Python) - LGPL licensed
- **Weather API**: Open-Meteo (free, no API key required)
- **HTTP Client**: httpx (async)
- **Platform**: Desktop (macOS, Windows, Linux)

## Project Structure

```
src/jms_wx/
├── __init__.py          # Package init, version
├── __main__.py          # Module entry point
├── main.py              # Application entry point
├── api/
│   ├── weather.py       # Open-Meteo weather client
│   └── geocoding.py     # Location search client
├── models/
│   └── weather.py       # WeatherCode, Location, forecasts
├── services/
│   └── advice_engine.py # Core USP - contextual advice generation
├── ui/
│   ├── main_window.py   # Main application window
│   ├── styles/
│   │   └── theme.py     # Colors, fonts, stylesheets
│   └── widgets/
│       ├── location_search.py   # City search widget
│       ├── current_weather.py   # Temperature display
│       ├── advice_card.py       # Advice list with icons
│       └── forecast.py          # 7-day forecast
└── utils/
    └── settings.py      # Persistence (JSON)
```

## Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Units | Metric only (Celsius) | Simplicity for MVP |
| Icons | Weather emoji | Cross-platform, no assets needed |
| Tone | Casual & friendly | Matches the USP of helpful advice |
| Locations | Single location | Simple UX, can expand later |
| Persistence | JSON file | No database dependency |

## Code Conventions

- **Models**: Dataclasses with type hints
- **API**: Async methods with httpx
- **UI**: Qt signals/slots pattern
- **Styling**: Centralized in `theme.py`
- **Advice**: Rule-based engine in `advice_engine.py`

## Running the App

```bash
# Install in development mode
pip install -e .

# Run
python -m jms_wx

# Or use the entry point
jms-wx
```

## Running Tests

```bash
pip install -e ".[dev]"
pytest
```

## Open-Meteo API Reference

**Geocoding** (city search):
```
https://geocoding-api.open-meteo.com/v1/search?name={city}&count=5
```

**Weather**:
```
https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,rain,weather_code,wind_speed_10m,wind_gusts_10m&hourly=temperature_2m,precipitation_probability,rain&daily=weather_code,temperature_2m_max,temperature_2m_min
```

## WMO Weather Codes

| Code | Meaning | Emoji |
|------|---------|-------|
| 0 | Clear sky | ☀️ |
| 1-3 | Mainly clear, partly cloudy, overcast | 🌤️⛅☁️ |
| 45, 48 | Fog | 🌫️ |
| 51-55 | Drizzle | 🌦️🌧️ |
| 61-65 | Rain | 🌧️ |
| 71-75 | Snow | 🌨️❄️ |
| 80-82 | Rain showers | 🌦️🌧️⛈️ |
| 95, 96, 99 | Thunderstorm | ⛈️ |

## Key Files for Development

| File | Purpose |
|------|---------|
| `services/advice_engine.py` | **Core USP** - Add new advice rules here |
| `models/weather.py` | Weather codes, data structures |
| `ui/styles/theme.py` | Colors, fonts, card styles |
| `api/weather.py` | API client - modify for new data fields |

## Settings Location

Settings are stored in platform-appropriate locations:
- **macOS**: `~/Library/Application Support/JMSWeather/settings.json`
- **Windows**: `%LOCALAPPDATA%/JMSWeather/settings.json`
- **Linux**: `~/.config/jms-weather/settings.json`
