"""Advice display widgets."""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
)
from PySide6.QtCore import Qt

from jms_wx.services import Advice, Severity, Category
from jms_wx.ui.styles.theme import (
    get_card_style,
    get_critical_text_style,
    COLORS,
)


class AdviceCard(QWidget):
    """Single advice card widget."""

    def __init__(self, advice: Advice, parent=None):
        super().__init__(parent)
        self.advice = advice
        self._setup_ui()

    def _setup_ui(self):
        """Set up the widget UI."""
        is_critical = self.advice.is_critical
        self.setStyleSheet(get_card_style(critical=is_critical))

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        # Category icon
        icon = self._get_category_icon()
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 20px;")
        layout.addWidget(icon_label)

        # Message
        message_label = QLabel(self.advice.message)
        message_label.setWordWrap(True)
        if is_critical:
            message_label.setStyleSheet(get_critical_text_style())
        else:
            message_label.setStyleSheet(f"color: {COLORS['text_primary']};")
        layout.addWidget(message_label, 1)

    def _get_category_icon(self) -> str:
        """Get icon for advice category."""
        icons = {
            Category.WARNING: "⚠️",
            Category.CLOTHING: "🧥",
            Category.ACCESSORIES: "🎒",
            Category.COMFORT: "💨",
            Category.PLANNING: "📅",
        }
        return icons.get(self.advice.category, "💡")


class AdviceListWidget(QWidget):
    """Widget displaying a list of advice cards."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        """Set up the widget UI."""
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(8)

        # Placeholder
        self.placeholder = QLabel("No advice available")
        self.placeholder.setStyleSheet(f"color: {COLORS['text_secondary']}; padding: 20px;")
        self.placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.placeholder)

    def set_advice(self, advice_list: list[Advice]):
        """Update the widget with advice."""
        # Clear existing cards
        while self.layout.count():
            item = self.layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not advice_list:
            self.placeholder = QLabel("Looking good! No specific advice right now.")
            self.placeholder.setStyleSheet(f"color: {COLORS['text_secondary']}; padding: 20px;")
            self.placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.layout.addWidget(self.placeholder)
            return

        # Add advice cards
        for advice in advice_list:
            card = AdviceCard(advice)
            self.layout.addWidget(card)
