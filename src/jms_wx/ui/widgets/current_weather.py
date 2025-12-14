"""Current weather display widget."""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
)
from PySide6.QtCore import Qt

from jms_wx.models import CurrentWeather
from jms_wx.ui.styles.theme import get_card_style, COLORS


class CurrentWeatherWidget(QWidget):
    """Widget displaying current weather conditions."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        """Set up the widget UI."""
        self.setStyleSheet(get_card_style())

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Left side - temperature and icon
        left = QVBoxLayout()
        left.setSpacing(4)

        # Weather emoji
        self.emoji_label = QLabel("🌤️")
        self.emoji_label.setStyleSheet("font-size: 48px;")
        left.addWidget(self.emoji_label)

        # Temperature
        self.temp_label = QLabel("--°")
        self.temp_label.setStyleSheet(f"""
            font-size: 48px;
            font-weight: 300;
            color: {COLORS["text_primary"]};
        """)
        left.addWidget(self.temp_label)

        # Condition
        self.condition_label = QLabel("--")
        self.condition_label.setStyleSheet(f"""
            font-size: 16px;
            color: {COLORS["text_secondary"]};
        """)
        left.addWidget(self.condition_label)

        layout.addLayout(left)
        layout.addStretch()

        # Right side - details
        right = QVBoxLayout()
        right.setSpacing(8)
        right.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Feels like
        self.feels_like_label = QLabel("Feels like --°")
        self.feels_like_label.setStyleSheet(f"color: {COLORS['text_secondary']};")
        right.addWidget(self.feels_like_label)

        # Wind
        self.wind_label = QLabel("Wind: -- km/h")
        self.wind_label.setStyleSheet(f"color: {COLORS['text_secondary']};")
        right.addWidget(self.wind_label)

        # Humidity
        self.humidity_label = QLabel("Humidity: --%")
        self.humidity_label.setStyleSheet(f"color: {COLORS['text_secondary']};")
        right.addWidget(self.humidity_label)

        layout.addLayout(right)

    def set_weather(self, weather: CurrentWeather):
        """Update the widget with weather data."""
        self.emoji_label.setText(weather.emoji)
        self.temp_label.setText(f"{weather.temperature:.0f}°")
        self.condition_label.setText(weather.description)
        self.feels_like_label.setText(f"Feels like {weather.apparent_temperature:.0f}°")
        self.wind_label.setText(f"Wind: {weather.wind_speed:.0f} km/h")
        self.humidity_label.setText(f"Humidity: {weather.humidity}%")
