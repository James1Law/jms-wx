"""Application theming and styling."""

# Color palette - modern, minimal
COLORS = {
    "background": "#f5f5f7",
    "surface": "#ffffff",
    "text_primary": "#1d1d1f",
    "text_secondary": "#6e6e73",
    "accent": "#0071e3",
    "accent_hover": "#0077ed",
    "critical_bg": "#fff5f5",
    "critical_border": "#ff3b30",
    "critical_text": "#c41e3a",
    "border": "#d2d2d7",
    "input_bg": "#ffffff",
}

# Font sizes
FONTS = {
    "title": 28,
    "subtitle": 18,
    "body": 14,
    "small": 12,
}


def get_stylesheet() -> str:
    """Get the main application stylesheet."""
    return f"""
        QMainWindow {{
            background-color: {COLORS["background"]};
        }}

        QWidget {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            font-size: {FONTS["body"]}px;
            color: {COLORS["text_primary"]};
        }}

        QLineEdit {{
            padding: 12px 16px;
            border: 1px solid {COLORS["border"]};
            border-radius: 10px;
            background-color: {COLORS["input_bg"]};
            font-size: {FONTS["body"]}px;
            selection-background-color: {COLORS["accent"]};
        }}

        QLineEdit:focus {{
            border-color: {COLORS["accent"]};
            outline: none;
        }}

        QPushButton {{
            padding: 12px 24px;
            border: none;
            border-radius: 10px;
            background-color: {COLORS["accent"]};
            color: white;
            font-size: {FONTS["body"]}px;
            font-weight: 500;
        }}

        QPushButton:hover {{
            background-color: {COLORS["accent_hover"]};
        }}

        QPushButton:pressed {{
            background-color: #005bb5;
        }}

        QPushButton:disabled {{
            background-color: {COLORS["border"]};
            color: {COLORS["text_secondary"]};
        }}

        QLabel {{
            color: {COLORS["text_primary"]};
        }}

        QListWidget {{
            border: 1px solid {COLORS["border"]};
            border-radius: 10px;
            background-color: {COLORS["surface"]};
            padding: 4px;
        }}

        QListWidget::item {{
            padding: 12px;
            border-radius: 6px;
        }}

        QListWidget::item:hover {{
            background-color: {COLORS["background"]};
        }}

        QListWidget::item:selected {{
            background-color: {COLORS["accent"]};
            color: white;
        }}

        QScrollArea {{
            border: none;
            background-color: transparent;
        }}

        QScrollBar:vertical {{
            width: 8px;
            background: transparent;
        }}

        QScrollBar::handle:vertical {{
            background: {COLORS["border"]};
            border-radius: 4px;
            min-height: 20px;
        }}

        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
    """


def get_card_style(critical: bool = False) -> str:
    """Get stylesheet for a card widget."""
    if critical:
        return f"""
            background-color: {COLORS["critical_bg"]};
            border: 2px solid {COLORS["critical_border"]};
            border-radius: 12px;
            padding: 16px;
        """
    return f"""
        background-color: {COLORS["surface"]};
        border: 1px solid {COLORS["border"]};
        border-radius: 12px;
        padding: 16px;
    """


def get_title_style() -> str:
    """Get stylesheet for title text."""
    return f"""
        font-size: {FONTS["title"]}px;
        font-weight: 600;
        color: {COLORS["text_primary"]};
    """


def get_subtitle_style() -> str:
    """Get stylesheet for subtitle text."""
    return f"""
        font-size: {FONTS["subtitle"]}px;
        font-weight: 500;
        color: {COLORS["text_primary"]};
    """


def get_secondary_text_style() -> str:
    """Get stylesheet for secondary text."""
    return f"""
        font-size: {FONTS["body"]}px;
        color: {COLORS["text_secondary"]};
    """


def get_critical_text_style() -> str:
    """Get stylesheet for critical warning text."""
    return f"""
        font-size: {FONTS["body"]}px;
        font-weight: 500;
        color: {COLORS["critical_text"]};
    """
