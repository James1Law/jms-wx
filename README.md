# JMS Weather

A desktop weather app that tells you what you actually need to know.

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![PySide6](https://img.shields.io/badge/PySide6-6.6+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## What Makes This Different?

Most weather apps bombard you with numbers. **JMS Weather tells you what to do about them.**

Instead of just showing "15°C, 70% chance of rain", you get:

> "Take an umbrella - rain expected around 3pm"

> "It's 12°C but feels like 8°C in the wind"

> "Bundle up - it's properly cold out there"

> "Nice now, but rain likely around 4pm - plan outdoor activities accordingly"

### Key Features

- **Contextual Advice** - Friendly, actionable suggestions based on current and forecast weather
- **Critical Warnings** - Storms, ice, and dangerous conditions highlighted prominently
- **Clean Interface** - Modern, minimal design focused on what matters
- **Remembers You** - Automatically loads your last searched location
- **Auto-Refresh** - Keeps data fresh every 30 minutes

## Screenshots

The app shows:
- Current temperature with weather emoji
- "Feels like" temperature and conditions
- **Advice cards** with category icons (the main feature!)
- 7-day forecast with high/low temps

## Installation

### Requirements
- Python 3.10 or higher
- macOS, Windows, or Linux

### Quick Start

```bash
# Clone the repository
git clone https://github.com/James1Law/jms-wx.git
cd jms-wx

# Install the package
pip install -e .

# Run the app
python -m jms_wx
```

Or after installation, simply run:
```bash
jms-wx
```

### Development Setup

```bash
# Install with development dependencies
pip install -e ".[dev]"

# Run tests
pytest
```

## How It Works

### The Advice Engine

The core of JMS Weather is the **advice engine** - a rule-based system that generates human-friendly recommendations based on weather conditions.

#### Advice Categories

| Category | Icon | Examples |
|----------|------|----------|
| **Warning** | ⚠️ | Thunderstorms, freezing conditions, dangerous winds |
| **Clothing** | 🧥 | "Bundle up", "T-shirt weather", "Light jacket" |
| **Accessories** | 🎒 | Umbrella, sunglasses, hat, gloves |
| **Comfort** | 💨 | Wind chill explanations, humidity notes |
| **Planning** | 📅 | "Rain expected later", "Temperature dropping tonight" |

#### Severity Levels

- **Critical** (red border) - Safety warnings: storms, ice, extreme conditions
- **Normal** - Everyday tips and suggestions

### Weather Data

Weather data comes from [Open-Meteo](https://open-meteo.com/), a free weather API that requires no API key:

- Current conditions (temperature, humidity, wind, precipitation)
- Hourly forecast (24 hours)
- Daily forecast (7 days)
- WMO weather codes with emoji mapping

## Tech Stack

| Component | Technology |
|-----------|------------|
| GUI Framework | [PySide6](https://doc.qt.io/qtforpython-6/) (Qt for Python) |
| Weather API | [Open-Meteo](https://open-meteo.com/) |
| HTTP Client | [httpx](https://www.python-httpx.org/) (async) |
| Data Models | Python dataclasses with type hints |

## Project Structure

```
jms-wx/
├── src/jms_wx/
│   ├── api/                 # Open-Meteo API clients
│   │   ├── weather.py       # Weather data fetching
│   │   └── geocoding.py     # City search
│   ├── models/              # Data structures
│   │   └── weather.py       # WeatherCode, Location, forecasts
│   ├── services/            # Business logic
│   │   └── advice_engine.py # THE CORE USP - contextual advice
│   ├── ui/                  # User interface
│   │   ├── main_window.py   # Main application window
│   │   ├── styles/          # Theming and colors
│   │   └── widgets/         # Reusable UI components
│   └── utils/               # Helpers
│       └── settings.py      # Persistence
├── tests/                   # Test suite
├── CLAUDE.md               # Development guide
└── README.md               # You are here
```

## Configuration

Settings are automatically saved to:
- **macOS**: `~/Library/Application Support/JMSWeather/settings.json`
- **Windows**: `%LOCALAPPDATA%/JMSWeather/settings.json`
- **Linux**: `~/.config/jms-weather/settings.json`

Currently stores:
- Last searched location (auto-loads on startup)
- Auto-refresh interval (default: 30 minutes)

## Roadmap

### Planned Features
- [ ] GPS location detection
- [ ] Hourly forecast view
- [ ] Weather notifications/alerts
- [ ] Multiple saved locations
- [ ] Dark mode theme
- [ ] Celsius/Fahrenheit toggle
- [ ] Customizable advice preferences

## Contributing

Contributions are welcome! The advice engine is designed to be easily extensible - adding new rules is straightforward.

### Adding New Advice Rules

Edit `src/jms_wx/services/advice_engine.py`:

```python
def _get_your_category_advice(self, weather: WeatherData) -> list[Advice]:
    advice = []

    if your_condition:
        advice.append(Advice(
            message="Your friendly advice message",
            severity=Severity.NORMAL,  # or CRITICAL
            category=Category.COMFORT,  # or WARNING, CLOTHING, etc.
            priority=50,  # Higher = shown first
        ))

    return advice
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

- Weather data provided by [Open-Meteo](https://open-meteo.com/)
- Built with [PySide6](https://doc.qt.io/qtforpython-6/) (Qt for Python)
- Weather codes based on [WMO standards](https://www.nodc.noaa.gov/archive/arc0021/0002199/1.1/data/0-data/HTML/WMO-CODE/WMO4677.HTM)

---

**JMS Weather** - Because knowing it's 15°C is less useful than knowing you need an umbrella.
