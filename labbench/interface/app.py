"""LabBench desktop application entry point."""

import sys
from pathlib import Path

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from labbench.interface.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("LabBench")
    app.setOrganizationName("LabBench")

    app.setFont(QFont(".AppleSystemUIFont", 10))

    stylesheet_path = (
        Path(__file__).parent / "styles" / "styles.qss"
    )

    app.setStyleSheet(
        stylesheet_path.read_text(encoding="utf-8")
    )

    window = MainWindow()
    window.showMaximized()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
