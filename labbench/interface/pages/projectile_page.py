"""Projectile Motion laboratory page."""

from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class ProjectilePage(QWidget):
    """Initial landing page for the Projectile Motion laboratory."""

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 15)
        layout.setSpacing(16)

        eyebrow = QLabel("LABORATORY 01")
        eyebrow.setObjectName("eyebrow")
        eyebrow.setStyleSheet("color: #55A7FF;")

        title = QLabel("Projectile Motion")
        title.setObjectName("page_title")

        subtitle = QLabel(
            "Configure and investigate ideal projectile motion."
        )
        subtitle.setObjectName("page_subtitle")

        layout.addWidget(eyebrow)
        layout.addWidget(title)
        layout.addWidget(subtitle)

        placeholder = QLabel(
            "The experiment configuration and trajectory "
            "visualisation workspace will be built here."
        )
        placeholder.setObjectName("card_description")
        placeholder.setWordWrap(True)

        layout.addSpacing(30)
        layout.addWidget(placeholder)
        layout.addStretch()
