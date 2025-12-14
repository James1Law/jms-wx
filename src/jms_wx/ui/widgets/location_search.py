"""Location search widget."""

import asyncio

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QListWidget,
    QListWidgetItem,
)
from PySide6.QtCore import Signal, Qt, QTimer

from jms_wx.api import GeocodingClient, GeocodingError
from jms_wx.models import Location


class LocationSearch(QWidget):
    """Widget for searching and selecting a location."""

    location_selected = Signal(Location)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.geocoding_client = GeocodingClient()
        self.search_results: list[Location] = []
        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._do_search)
        self._skip_next_search = False  # Flag to prevent search after selection

        self._setup_ui()

    def _setup_ui(self):
        """Set up the widget UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Search row
        search_row = QHBoxLayout()
        search_row.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search for a city...")
        self.search_input.textChanged.connect(self._on_text_changed)
        self.search_input.returnPressed.connect(self._do_search)
        search_row.addWidget(self.search_input, 1)

        self.search_button = QPushButton("Search")
        self.search_button.clicked.connect(self._do_search)
        search_row.addWidget(self.search_button)

        layout.addLayout(search_row)

        # Results list (hidden by default)
        self.results_list = QListWidget()
        self.results_list.setMaximumHeight(200)
        self.results_list.itemClicked.connect(self._on_result_clicked)
        self.results_list.hide()
        layout.addWidget(self.results_list)

    def _on_text_changed(self, text: str):
        """Handle search input text changes."""
        # Skip search if we just selected a location
        if self._skip_next_search:
            self._skip_next_search = False
            return

        # Debounce search - wait 300ms after typing stops
        self._search_timer.stop()
        if len(text.strip()) >= 2:
            self._search_timer.start(300)
        else:
            self.results_list.hide()

    def _do_search(self):
        """Perform the location search."""
        query = self.search_input.text().strip()
        if not query:
            return

        self.search_button.setEnabled(False)
        self.search_button.setText("...")

        # Run async search
        QTimer.singleShot(0, lambda: self._run_search(query))

    def _run_search(self, query: str):
        """Run the async search."""
        async def search():
            try:
                results = await self.geocoding_client.search(query)
                self._on_search_complete(results)
            except GeocodingError as e:
                self._on_search_error(str(e))
            except Exception as e:
                self._on_search_error(f"Search failed: {e}")

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(search())
        finally:
            loop.close()

    def _on_search_complete(self, results: list[Location]):
        """Handle search completion."""
        self.search_button.setEnabled(True)
        self.search_button.setText("Search")

        self.search_results = results
        self.results_list.clear()

        if not results:
            item = QListWidgetItem("No locations found")
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            self.results_list.addItem(item)
        else:
            for location in results:
                item = QListWidgetItem(location.display_name)
                item.setData(Qt.ItemDataRole.UserRole, location)
                self.results_list.addItem(item)

        self.results_list.show()

    def _on_search_error(self, message: str):
        """Handle search error."""
        self.search_button.setEnabled(True)
        self.search_button.setText("Search")

        self.results_list.clear()
        item = QListWidgetItem(f"Error: {message}")
        item.setFlags(Qt.ItemFlag.NoItemFlags)
        self.results_list.addItem(item)
        self.results_list.show()

    def _on_result_clicked(self, item: QListWidgetItem):
        """Handle result selection."""
        location = item.data(Qt.ItemDataRole.UserRole)
        if location:
            self.results_list.hide()
            self._skip_next_search = True  # Don't re-search after setting text
            self.search_input.setText(location.display_name)
            self.location_selected.emit(location)
