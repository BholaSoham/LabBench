
"""Main LabBench window with animated page transitions."""

from PySide6.QtCore import (
    QEasingCurve,
    QParallelAnimationGroup,
    QPropertyAnimation,
    QPoint,
)
from PySide6.QtWidgets import (
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
    QGraphicsOpacityEffect,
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
        self.page_effects = {}
        self._transition_group = None
        self._current_page_id = None

        # Home page and its card-navigation signal.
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

        effect = QGraphicsOpacityEffect(page)
        effect.setOpacity(1.0)
        page.setGraphicsEffect(effect)

        self.page_effects[page_id] = effect

    def navigate(self, page_id, animated=True):
        if page_id not in self.page_indices:
            return

        if page_id == self._current_page_id:
            return

        self.navigation.set_active(page_id)

        page = self.pages.widget(self.page_indices[page_id])

        # Stop any previous transition before starting another.
        if self._transition_group is not None:
            self._transition_group.stop()
            self._transition_group.deleteLater()
            self._transition_group = None

        self.pages.setCurrentWidget(page)

        effect = self.page_effects[page_id]
        effect.setOpacity(1.0)

        if not animated or self._current_page_id is None:
            page.move(0, 0)
            self._current_page_id = page_id
            return

        duration = ANIMATION["page_duration_ms"]

        start_position = QPoint(22, 0)
        target_position = QPoint(0, 0)

        page.move(start_position)
        effect.setOpacity(0.0)

        fade = QPropertyAnimation(effect, b"opacity")
        fade.setDuration(duration)
        fade.setStartValue(0.0)
        fade.setEndValue(1.0)
        fade.setEasingCurve(QEasingCurve.Type.OutCubic)

        slide = QPropertyAnimation(page, b"pos")
        slide.setDuration(duration)
        slide.setStartValue(start_position)
        slide.setEndValue(target_position)
        slide.setEasingCurve(QEasingCurve.Type.OutCubic)

        group = QParallelAnimationGroup(self)
        group.addAnimation(fade)
        group.addAnimation(slide)

        group.finished.connect(lambda p=page: p.move(0, 0))

        self._transition_group = group
        self._current_page_id = page_id

        group.start()
