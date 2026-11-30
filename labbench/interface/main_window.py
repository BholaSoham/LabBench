
"""Main LabBench window with lightweight animated page transitions."""

from PySide6.QtCore import (
    QEasingCurve,
    QPropertyAnimation,
    QPoint,
)
from PySide6.QtWidgets import (
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)
from labbench.interface.components.top_navigation import TopNavigation
from labbench.interface.pages.home_page import HomePage
from labbench.interface.pages.projectile_page import ProjectilePage
from labbench.interface.pages.waves_page import WavesPage
from labbench.interface.styles.theme import ANIMATION, WINDOW


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "LabBench — Computational Physics Laboratory"
        )
        self.setMinimumSize(
            WINDOW["minimum_width"], WINDOW["minimum_height"]
        )
        self.resize(
            WINDOW["default_width"], WINDOW["default_height"]
        )

        root = QWidget()
        root.setObjectName("app_root")
        self.setCentralWidget(root)

        layout = QVBoxLayout(root)
        layout.setContentsMargins(30, 23, 30, 25)
        layout.setSpacing(25)

        self.navigation = TopNavigation()
        layout.addWidget(self.navigation)

        self.pages = QStackedWidget()
        self.pages.setObjectName("page_stack")
        layout.addWidget(self.pages, 1)

        self.page_indices = {}
        self._transition_animation = None
        self._current_page_id = None

        # Create pages once and retain them.
        self.home_page = HomePage()
        self.home_page.lab_selected.connect(self.navigate)

        self._add_page("home", self.home_page)
        self._add_page("projectile", ProjectilePage())
        self._add_page("waves", WavesPage())

        self.navigation.navigation_changed.connect(self.navigate)

        self.navigate("home", animated=False)

    def _add_page(self, page_id, page):
        index = self.pages.addWidget(page)
        self.page_indices[page_id] = index

    def navigate(self, page_id, animated=True):
        if page_id not in self.page_indices:
            return

        if page_id == self._current_page_id:
            return

        self.navigation.set_active(page_id)

        page = self.pages.widget(self.page_indices[page_id])

        # Stop any previous transition.
        if self._transition_animation is not None:
            self._transition_animation.stop()
            self._transition_animation.deleteLater()
            self._transition_animation = None

        self.pages.setCurrentWidget(page)

        if not animated or self._current_page_id is None:
            page.move(0, 0)
            self._current_page_id = page_id
            return

        # Lightweight slide only. Avoid opacity effects on
        # expensive scientific plotting widgets.
        duration = min(
            ANIMATION["page_duration_ms"], 180
        )

        start_position = QPoint(12, 0)
        target_position = QPoint(0, 0)

        page.move(start_position)

        animation = QPropertyAnimation(page, b"pos", self)
        animation.setDuration(duration)
        animation.setStartValue(start_position)
        animation.setEndValue(target_position)
        animation.setEasingCurve(
            QEasingCurve.Type.OutCubic
        )

        animation.finished.connect(
            lambda p=page: p.move(0, 0)
        )

        self._transition_animation = animation
        self._current_page_id = page_id

        animation.start()
