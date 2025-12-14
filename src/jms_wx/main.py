"""Application entry point."""

import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from jms_wx.ui.main_window import MainWindow


def main():
    """Run the application."""
    # Enable high DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("JMS Weather")
    app.setApplicationDisplayName("JMS Weather")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
