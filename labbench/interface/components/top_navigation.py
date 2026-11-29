
"""Floating navigation with a correctly initialised sliding indicator."""

from PySide6.QtCore import (
    Signal, Qt, QPropertyAnimation, QEasingCurve, QTimer
)
from PySide6.QtWidgets import (
    QLabel, QHBoxLayout, QToolButton, QVBoxLayout, QWidget
)

from labbench.interface.components.glass_panel import GlassPanel
from labbench.interface.styles.theme import ANIMATION, COLORS


class TopNavigation(QWidget):
    navigation_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        brand_layout = QVBoxLayout()
        brand_layout.setSpacing(0)

        brand = QLabel("LabBench")
        brand.setStyleSheet(
            f"font-size: 21px; font-weight: 750; color: {COLORS['text']};"
        )

        subtitle = QLabel("COMPUTATIONAL PHYSICS")
        subtitle.setStyleSheet(
            f"font-size: 9px; letter-spacing: 2px; color: {COLORS['muted']};"
        )

        brand_layout.addWidget(brand)
        brand_layout.addWidget(subtitle)
        layout.addLayout(brand_layout)
        layout.addStretch()

        self.pill = GlassPanel(radius=25, texture_strength=0.035)
        self.pill.setFixedHeight(54)

        pill_layout = QHBoxLayout(self.pill)
        pill_layout.setContentsMargins(6, 6, 6, 6)
        pill_layout.setSpacing(4)

        self.indicator = QWidget(self.pill)
        self.indicator.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )
        self.indicator.setStyleSheet("""
            background-color: rgba(196, 154, 104, 48);
            border: 1px solid rgba(218, 190, 151, 90);
            border-radius: 19px;
        """)
        self.indicator.setGeometry(6, 6, 0, 40)
        self.indicator.hide()

        self.buttons = {}
        self._active_page = "home"
        self._shown_once = False

        self._add_button(pill_layout, "Overview", "home")
        self._add_button(pill_layout, "Projectile", "projectile")
        self._add_button(pill_layout, "Waves", "waves")

        layout.addWidget(self.pill)
        layout.addStretch()

        self.status = QLabel("●  READY")
        self.status.setStyleSheet(
            f"color: {COLORS['success']}; font-size: 10px; "
            "font-weight: 700; letter-spacing: 1px;"
        )
        layout.addWidget(self.status)

        self.animation = QPropertyAnimation(
            self.indicator, b"geometry", self
        )
        self.animation.setDuration(
            ANIMATION["navigation_duration_ms"]
        )
        self.animation.setEasingCurve(
            QEasingCurve.Type.OutCubic
        )

    def _add_button(self, layout, label, page_id):
        button = QToolButton()
        button.setText(label)
        button.setCheckable(True)
        button.setAutoExclusive(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setMinimumWidth(94)
        button.setMinimumHeight(40)

        button.setStyleSheet(f"""
            QToolButton {{
                color: {COLORS['muted']};
                background: transparent;
                border: 1px solid transparent;
                border-radius: 19px;
                padding: 7px 15px;
                font-weight: 600;
            }}
            QToolButton:hover {{
                color: {COLORS['text']};
            }}
            QToolButton:checked {{
                color: {COLORS['text']};
                background: transparent;
                border: 1px solid transparent;
            }}
        """)

        button.clicked.connect(
            lambda checked=False, key=page_id:
            self.navigation_changed.emit(key)
        )

        self.buttons[page_id] = button
        layout.addWidget(button)

    def showEvent(self, event):
        super().showEvent(event)

        if not self._shown_once:
            self._shown_once = True
            QTimer.singleShot(0, self._initialise_indicator)

    def _initialise_indicator(self):
        if not self.isVisible():
            return

        self.pill.layout().activate()
        self.layout().activate()
        self._move_indicator(self._active_page, animated=False)

    def set_active(self, page_id):
        if page_id not in self.buttons:
            return

        self._active_page = page_id
        self.buttons[page_id].setChecked(True)

        if self.indicator.isVisible():
            self._move_indicator(page_id, animated=True)
        elif self._shown_once:
            QTimer.singleShot(
                0,
                lambda: self._move_indicator(page_id, animated=False),
            )

    def _move_indicator(self, page_id, animated=True):
        button = self.buttons.get(page_id)
        if button is None:
            return

        self.pill.layout().activate()

        target = button.geometry()

        if target.width() <= 0 or target.height() <= 0:
            return

        if not animated or not self.indicator.isVisible():
            self.animation.stop()
            self.indicator.setGeometry(target)
            self.indicator.show()
        else:
            self.animation.stop()
            self.animation.setStartValue(self.indicator.geometry())
            self.animation.setEndValue(target)
            self.animation.start()

        self._active_page = page_id

        for nav_button in self.buttons.values():
            nav_button.raise_()

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if self._shown_once:
            QTimer.singleShot(
                0,
                lambda: self._move_indicator(
                    self._active_page, animated=False
                ),
            )
