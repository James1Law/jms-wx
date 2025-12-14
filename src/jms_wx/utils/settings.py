"""Application settings and persistence."""

import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Any

from jms_wx.models import Location


def get_settings_path() -> Path:
    """Get the path to the settings file."""
    # Use platform-appropriate config directory
    import platform

    system = platform.system()
    if system == "Darwin":  # macOS
        config_dir = Path.home() / "Library" / "Application Support" / "JMSWeather"
    elif system == "Windows":
        config_dir = Path.home() / "AppData" / "Local" / "JMSWeather"
    else:  # Linux and others
        config_dir = Path.home() / ".config" / "jms-weather"

    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir / "settings.json"


@dataclass
class Settings:
    """Application settings."""

    # Last used location
    last_location_name: str | None = None
    last_location_country: str | None = None
    last_location_lat: float | None = None
    last_location_lon: float | None = None
    last_location_timezone: str | None = None
    last_location_admin1: str | None = None

    # Preferences
    auto_refresh_minutes: int = 30

    def get_last_location(self) -> Location | None:
        """Get the last used location, if any."""
        if self.last_location_name and self.last_location_lat is not None:
            return Location(
                name=self.last_location_name,
                country=self.last_location_country or "",
                latitude=self.last_location_lat,
                longitude=self.last_location_lon or 0,
                timezone=self.last_location_timezone or "auto",
                admin1=self.last_location_admin1,
            )
        return None

    def set_last_location(self, location: Location):
        """Save a location as the last used."""
        self.last_location_name = location.name
        self.last_location_country = location.country
        self.last_location_lat = location.latitude
        self.last_location_lon = location.longitude
        self.last_location_timezone = location.timezone
        self.last_location_admin1 = location.admin1

    def save(self):
        """Save settings to disk."""
        path = get_settings_path()
        data = asdict(self)
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    @classmethod
    def load(cls) -> "Settings":
        """Load settings from disk, or return defaults."""
        path = get_settings_path()
        if not path.exists():
            return cls()

        try:
            with open(path) as f:
                data = json.load(f)
            return cls(**data)
        except (json.JSONDecodeError, TypeError, KeyError):
            # Corrupted or incompatible settings, return defaults
            return cls()
