
"""Editorial LabBench home page with clickable laboratory cards."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QLabel, QVBoxLayout, QHBoxLayout, QWidget
)

from labbench.interface.components.glass_panel import GlassPanel
from labbench.interface.components.scientific_preview import ScientificPreview
from labbench.interface.styles.theme import COLORS


class ClickableGlassPanel(GlassPanel):
    """Glass panel that behaves like a clickable navigation card."""

    clicked = Signal()

    def __init__(self, parent=None, radius=22):
        super().__init__(parent, radius=radius)

        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground, False
        )

    def mouseReleaseEvent(self, event):
        if (
            event.button() == Qt.MouseButton.LeftButton
            and self.rect().contains(event.position().toPoint())
        ):
            self.clicked.emit()

        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event):
        if event.key() in (
            Qt.Key.Key_Return,
            Qt.Key.Key_Enter,
            Qt.Key.Key_Space,
        ):
            self.clicked.emit()
            event.accept()
            return

        super().keyPressEvent(event)


class HomePage(QWidget):
    lab_selected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 18, 5, 8)
        layout.setSpacing(19)

        eyebrow = QLabel("THE COMPUTATIONAL PHYSICS WORKSPACE")
        eyebrow.setObjectName("eyebrow")

        title = QLabel("Understand the motion.\nExplore the science.")
        title.setStyleSheet(
            f"font-size: 35px; font-weight: 750; color: {COLORS['text']};"
        )

        subtitle = QLabel(
            "A laboratory for building experiments, testing physical "
            "models and visualising scientific results."
        )
        subtitle.setObjectName("page_subtitle")

        layout.addWidget(eyebrow)
        layout.addWidget(title)
        layout.addWidget(subtitle)

        previews = QHBoxLayout()
        previews.setSpacing(18)

        projectile_card = self._create_preview_card(
            "LAB 01  /  MECHANICS",
            "Projectile Motion",
            "Trajectory and kinematics",
            "projectile",
            COLORS["projectile"],
        )
        projectile_card.clicked.connect(
            lambda: self.lab_selected.emit("projectile")
        )

        waves_card = self._create_preview_card(
            "LAB 02  /  WAVE PHYSICS",
            "Waves",
            "Harmonic propagation",
            "waves",
            COLORS["waves"],
        )
        waves_card.clicked.connect(
            lambda: self.lab_selected.emit("waves")
        )

        previews.addWidget(projectile_card)
        previews.addWidget(waves_card)

        layout.addLayout(previews, 1)

        information = GlassPanel(radius=20)
        information.setFixedHeight(58)

        info_layout = QHBoxLayout(information)
        info_layout.setContentsMargins(20, 10, 20, 10)

        info_heading = QLabel("YOUR LABORATORY")
        info_heading.setStyleSheet(
            f"font-size: 10px; font-weight: 700; "
            f"letter-spacing: 1.5px; color: {COLORS['muted']};"
        )

        info_description = QLabel(
            "Two laboratories. Specialised scientific models. "
            "One computational environment."
        )
        info_description.setObjectName("card_description")

        info_layout.addWidget(info_heading)
        info_layout.addStretch()
        info_layout.addWidget(info_description)

        layout.addWidget(information)

    def _create_preview_card(
        self, eyebrow, title, description, mode, accent
    ):
        card = ClickableGlassPanel(radius=22)
        card.setMinimumHeight(310)
        card.setAccessibleName(f"Open {title} laboratory")
        card.setAccessibleDescription(
            f"Open the {title} experiment workspace."
        )

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 17)
        card_layout.setSpacing(9)

        tag = QLabel(eyebrow)
        tag.setStyleSheet(
            f"color: {accent}; font-size: 10px; "
            "font-weight: 700; letter-spacing: 1.5px;"
        )

        heading = QLabel(title)
        heading.setStyleSheet(
            f"font-size: 21px; font-weight: 700; color: {COLORS['text']};"
        )

        detail = QLabel(description)
        detail.setStyleSheet(
            f"font-size: 12px; color: {COLORS['muted']};"
        )

        preview = ScientificPreview(mode=mode, accent=accent)

        # Let clicks on the card's contents reach the card itself.
        for child in (tag, heading, detail, preview):
            child.setAttribute(
                Qt.WidgetAttribute.WA_TransparentForMouseEvents
            )

        card_layout.addWidget(tag)
        card_layout.addWidget(heading)
        card_layout.addWidget(detail)
        card_layout.addSpacing(5)
        card_layout.addWidget(preview, 1)

        return card
