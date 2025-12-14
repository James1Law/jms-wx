"""Main application window."""

import asyncio
from datetime import datetime

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QStackedWidget,
    QScrollArea,
    QFrame,
    QPushButton,
)
from PySide6.QtCore import Qt, Slot, QTimer
from PySide6.QtGui import QFont

from jms_wx.ui.styles.theme import get_stylesheet, get_title_style, get_secondary_text_style, COLORS
from jms_wx.ui.widgets.location_search import LocationSearch
from jms_wx.ui.widgets.current_weather import CurrentWeatherWidget
from jms_wx.ui.widgets.advice_card import AdviceListWidget
from jms_wx.ui.widgets.forecast import ForecastWidget
from jms_wx.api import WeatherClient, WeatherAPIError
from jms_wx.services import AdviceEngine
from jms_wx.models import Location, WeatherData
from jms_wx.utils import Settings


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("JMS Weather")
        self.setMinimumSize(400, 600)
        self.resize(450, 700)

        # Apply stylesheet
        self.setStyleSheet(get_stylesheet())

        # Services
        self.weather_client = WeatherClient()
        self.advice_engine = AdviceEngine()
        self.settings = Settings.load()

        # State
        self.current_location: Location | None = None
        self.current_weather: WeatherData | None = None

        # Auto-refresh timer
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self._on_auto_refresh)

        # Set up UI
        self._setup_ui()

        # Load last location if available
        self._load_last_location()

    def _setup_ui(self):
        """Set up the user interface."""
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # Location search
        self.location_search = LocationSearch()
        self.location_search.location_selected.connect(self._on_location_selected)
        layout.addWidget(self.location_search)

        # Stacked widget for different states
        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 1)

        # Welcome state
        self._setup_welcome_view()

        # Loading state
        self._setup_loading_view()

        # Weather display state
        self._setup_weather_view()

        # Error state
        self._setup_error_view()

        # Start with welcome
        self.stack.setCurrentIndex(0)

    def _setup_welcome_view(self):
        """Set up the welcome/empty state view."""
        welcome = QWidget()
        layout = QVBoxLayout(welcome)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        emoji = QLabel("🌤️")
        emoji.setStyleSheet("font-size: 64px;")
        emoji.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(emoji)

        title = QLabel("Welcome to JMS Weather")
        title.setStyleSheet(get_title_style())
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Search for a location to get started")
        subtitle.setStyleSheet(get_secondary_text_style())
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        self.stack.addWidget(welcome)

    def _setup_loading_view(self):
        """Set up the loading state view."""
        loading = QWidget()
        layout = QVBoxLayout(loading)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        spinner = QLabel("⏳")
        spinner.setStyleSheet("font-size: 48px;")
        spinner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(spinner)

        text = QLabel("Fetching weather...")
        text.setStyleSheet(get_secondary_text_style())
        text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(text)

        self.stack.addWidget(loading)

    def _setup_weather_view(self):
        """Set up the weather display view."""
        # Scroll area for weather content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet(f"QScrollArea {{ background-color: {COLORS['background']}; }}")

        weather_container = QWidget()
        weather_container.setStyleSheet(f"background-color: {COLORS['background']};")
        self.weather_layout = QVBoxLayout(weather_container)
        self.weather_layout.setContentsMargins(0, 0, 0, 0)
        self.weather_layout.setSpacing(16)

        # Header row with location and refresh button
        header_row = QHBoxLayout()
        header_row.setSpacing(12)

        # Location name
        self.location_label = QLabel()
        self.location_label.setStyleSheet(get_title_style())
        header_row.addWidget(self.location_label, 1)

        # Refresh button
        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.setFixedWidth(80)
        self.refresh_button.setStyleSheet(f"""
            QPushButton {{
                padding: 8px 16px;
                font-size: 12px;
                background-color: {COLORS["surface"]};
                color: {COLORS["accent"]};
                border: 1px solid {COLORS["accent"]};
            }}
            QPushButton:hover {{
                background-color: {COLORS["accent"]};
                color: white;
            }}
        """)
        self.refresh_button.clicked.connect(self._on_refresh_clicked)
        header_row.addWidget(self.refresh_button)

        self.weather_layout.addLayout(header_row)

        # Last updated
        self.updated_label = QLabel()
        self.updated_label.setStyleSheet(get_secondary_text_style())
        self.weather_layout.addWidget(self.updated_label)

        # Current weather widget
        self.current_weather_widget = CurrentWeatherWidget()
        self.weather_layout.addWidget(self.current_weather_widget)

        # Advice section
        advice_title = QLabel("What you need to know")
        advice_title.setStyleSheet("font-size: 16px; font-weight: 600; margin-top: 8px;")
        self.weather_layout.addWidget(advice_title)

        self.advice_widget = AdviceListWidget()
        self.weather_layout.addWidget(self.advice_widget)

        # Forecast section
        forecast_title = QLabel("This week")
        forecast_title.setStyleSheet("font-size: 16px; font-weight: 600; margin-top: 8px;")
        self.weather_layout.addWidget(forecast_title)

        self.forecast_widget = ForecastWidget()
        self.weather_layout.addWidget(self.forecast_widget)

        # Spacer
        self.weather_layout.addStretch()

        scroll.setWidget(weather_container)
        self.stack.addWidget(scroll)

    def _setup_error_view(self):
        """Set up the error state view."""
        error = QWidget()
        layout = QVBoxLayout(error)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        emoji = QLabel("😕")
        emoji.setStyleSheet("font-size: 48px;")
        emoji.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(emoji)

        self.error_label = QLabel("Something went wrong")
        self.error_label.setStyleSheet(get_secondary_text_style())
        self.error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.error_label.setWordWrap(True)
        layout.addWidget(self.error_label)

        self.stack.addWidget(error)

    @Slot(Location)
    def _on_location_selected(self, location: Location):
        """Handle location selection."""
        self.current_location = location
        self._save_location(location)
        self._fetch_weather()

    def _fetch_weather(self):
        """Fetch weather for the current location."""
        if not self.current_location:
            return

        # Show loading
        self.stack.setCurrentIndex(1)

        # Run async fetch
        # Using QTimer to run in event loop since we can't use async directly in slots
        QTimer.singleShot(0, self._do_fetch_weather)

    def _do_fetch_weather(self):
        """Actually fetch the weather (called from timer)."""
        import asyncio

        async def fetch():
            try:
                weather = await self.weather_client.get_weather(self.current_location)
                self._on_weather_received(weather)
            except WeatherAPIError as e:
                self._on_weather_error(str(e))
            except Exception as e:
                self._on_weather_error(f"Unexpected error: {e}")

        # Run the async function
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(fetch())
        finally:
            loop.close()

    def _on_weather_received(self, weather: WeatherData):
        """Handle successful weather fetch."""
        self.current_weather = weather

        # Update location label
        self.location_label.setText(weather.location.display_name)
        self.updated_label.setText(f"Updated {weather.fetched_at.strftime('%-I:%M %p')}")

        # Update current weather
        self.current_weather_widget.set_weather(weather.current)

        # Generate and display advice
        advice = self.advice_engine.get_advice(weather)
        self.advice_widget.set_advice(advice)

        # Update forecast
        self.forecast_widget.set_forecast(weather.daily)

        # Show weather view
        self.stack.setCurrentIndex(2)

        # Start auto-refresh
        self._start_auto_refresh()

    def _on_weather_error(self, message: str):
        """Handle weather fetch error."""
        self.error_label.setText(message)
        self.stack.setCurrentIndex(3)

    def _load_last_location(self):
        """Load the last used location from settings."""
        location = self.settings.get_last_location()
        if location:
            self.current_location = location
            self.location_search._skip_next_search = True  # Don't trigger search
            self.location_search.search_input.setText(location.display_name)
            self._fetch_weather()

    def _save_location(self, location: Location):
        """Save a location to settings."""
        self.settings.set_last_location(location)
        self.settings.save()

    def _start_auto_refresh(self):
        """Start the auto-refresh timer."""
        interval_ms = self.settings.auto_refresh_minutes * 60 * 1000
        self.refresh_timer.start(interval_ms)

    def _stop_auto_refresh(self):
        """Stop the auto-refresh timer."""
        self.refresh_timer.stop()

    @Slot()
    def _on_refresh_clicked(self):
        """Handle refresh button click."""
        if self.current_location:
            self._fetch_weather()

    @Slot()
    def _on_auto_refresh(self):
        """Handle auto-refresh timer."""
        if self.current_location and self.stack.currentIndex() == 2:
            # Only refresh if we're on the weather view
            self._fetch_weather()
