"""Waves laboratory page."""

from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class WavesPage(QWidget):
    """Initial landing page for the Waves laboratory."""

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 15)
        layout.setSpacing(16)

        eyebrow = QLabel("LABORATORY 02")
        eyebrow.setObjectName("eyebrow")
        eyebrow.setStyleSheet("color: #A78BFA;")

        title = QLabel("Waves")
        title.setObjectName("page_title")

        subtitle = QLabel(
            "Explore wave phenomena across multiple scientific domains."
        )
        subtitle.setObjectName("page_subtitle")

        layout.addWidget(eyebrow)
        layout.addWidget(title)
        layout.addWidget(subtitle)

        placeholder = QLabel(
            "The experiment selector, configuration controls "
            "and wave visualisation workspace is being built here."
        )
        placeholder.setObjectName("card_description")
        placeholder.setWordWrap(True)

        layout.addSpacing(30)
        layout.addWidget(placeholder)
        layout.addStretch()
