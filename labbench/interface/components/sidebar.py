"""Main navigation sidebar."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QToolButton,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QToolButton

class Sidebar(QFrame):
    """Pill-style navigation for the LabBench application."""

    navigation_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("sidebar")
        self.setFixedWidth(235)

        self._buttons = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 22, 15, 18)
        layout.setSpacing(9)

        brand = QLabel("LabBench")
        brand.setObjectName("brand")

        subtitle = QLabel("COMPUTATIONAL PHYSICS")
        subtitle.setObjectName("brand_subtitle")

        layout.addWidget(brand)
        layout.addWidget(subtitle)
        layout.addSpacing(35)

        section = QLabel("WORKSPACE")
        section.setObjectName("section_label")
        layout.addWidget(section)
        layout.addSpacing(5)

        self._add_navigation(layout, "Home", "⌂", "home")
        self._add_navigation(layout, "Projectile Motion", "↗", "projectile")
        self._add_navigation(layout, "Waves", "∿", "waves")

        layout.addStretch()

        footer = QLabel("LABBENCH  •  VERSION 0.1")
        footer.setObjectName("section_label")
        footer.setWordWrap(True)
        layout.addWidget(footer)

        self.set_active("home")

    def _add_navigation(self, layout, label, symbol, page_id):
        button = QToolButton()
        button.setObjectName("nav_button")
        button.setText(f"{symbol}    {label}")
        button.setCheckable(True)
        button.setAutoExclusive(True)
        button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextOnly
        )
        button.setMinimumHeight(45)
        button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        button.clicked.connect(
            lambda checked=False, key=page_id:
            self.navigation_changed.emit(key)
        )

        self._buttons[page_id] = button
        layout.addWidget(button)

    def set_active(self, page_id):
        """Set the active navigation item."""
        if page_id in self._buttons:
            self._buttons[page_id].setChecked(True)
