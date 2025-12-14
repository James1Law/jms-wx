"""Forecast display widget."""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
)
from PySide6.QtCore import Qt

from jms_wx.models import DailyForecast
from jms_wx.ui.styles.theme import get_card_style, COLORS


class ForecastDayWidget(QWidget):
    """Single day forecast widget."""

    def __init__(self, forecast: DailyForecast, is_today: bool = False, parent=None):
        super().__init__(parent)
        self.forecast = forecast
        self.is_today = is_today
        self._setup_ui()

    def _setup_ui(self):
        """Set up the widget UI."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)

        # Day name
        if self.is_today:
            day_name = "Today"
        else:
            day_name = self.forecast.date.strftime("%A")

        day_label = QLabel(day_name)
        day_label.setFixedWidth(80)
        if self.is_today:
            day_label.setStyleSheet(f"font-weight: 600; color: {COLORS['text_primary']};")
        else:
            day_label.setStyleSheet(f"color: {COLORS['text_secondary']};")
        layout.addWidget(day_label)

        # Weather icon
        icon_label = QLabel(self.forecast.emoji)
        icon_label.setStyleSheet("font-size: 20px;")
        icon_label.setFixedWidth(30)
        layout.addWidget(icon_label)

        # Description (compact)
        desc_label = QLabel(self.forecast.description)
        desc_label.setStyleSheet(f"color: {COLORS['text_secondary']};")
        layout.addWidget(desc_label, 1)

        # Temperature range
        temp_label = QLabel(f"{self.forecast.temperature_max:.0f}° / {self.forecast.temperature_min:.0f}°")
        temp_label.setStyleSheet(f"color: {COLORS['text_primary']}; font-weight: 500;")
        temp_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(temp_label)


class ForecastWidget(QWidget):
    """Widget displaying the weekly forecast."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        """Set up the widget UI."""
        self.setStyleSheet(get_card_style())

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(8, 8, 8, 8)
        self.layout.setSpacing(0)

    def set_forecast(self, daily: list[DailyForecast]):
        """Update the widget with forecast data."""
        # Clear existing
        while self.layout.count():
            item = self.layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Add days
        for i, day in enumerate(daily[:7]):  # Max 7 days
            day_widget = ForecastDayWidget(day, is_today=(i == 0))
            self.layout.addWidget(day_widget)

            # Add separator except after last item
            if i < len(daily) - 1 and i < 6:
                separator = QFrame()
                separator.setFrameShape(QFrame.Shape.HLine)
                separator.setStyleSheet(f"background-color: {COLORS['border']}; max-height: 1px;")
                self.layout.addWidget(separator)
