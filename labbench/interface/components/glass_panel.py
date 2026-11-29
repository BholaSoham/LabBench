
"""Warm frosted-glass surface with safe custom painting."""

import random

from PySide6.QtCore import Qt, QPoint, Property, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import (
    QColor, QImage, QLinearGradient, QPainter,
    QPainterPath, QPen, QPixmap
)
from PySide6.QtWidgets import QFrame


class GlassPanel(QFrame):
    def __init__(self, parent=None, radius=22, texture_strength=0.045):
        super().__init__(parent)

        self.radius = radius
        self.texture_strength = texture_strength
        self._hover_progress = 0.0

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setMouseTracking(True)

        # Deliberately no QGraphicsDropShadowEffect:
        # custom-painted widgets can conflict with its offscreen rendering.

        self._noise = self._create_noise_texture()

        self._hover_animation = QPropertyAnimation(
            self, b"hoverProgress", self
        )
        self._hover_animation.setDuration(220)
        self._hover_animation.setEasingCurve(
            QEasingCurve.Type.OutCubic
        )

    @staticmethod
    def _create_noise_texture():
        size = 128
        image = QImage(size, size, QImage.Format.Format_ARGB32)
        rng = random.Random(42)

        for y in range(size):
            for x in range(size):
                value = rng.randint(190, 255)
                image.setPixelColor(
                    x, y, QColor(value, value, value, 100)
                )

        return QPixmap.fromImage(image)

    def get_hover_progress(self):
        return self._hover_progress

    def set_hover_progress(self, value):
        self._hover_progress = value
        self.update()

    hoverProgress = Property(
        float, get_hover_progress, set_hover_progress
    )

    def enterEvent(self, event):
        self._hover_animation.stop()
        self._hover_animation.setStartValue(self._hover_progress)
        self._hover_animation.setEndValue(1.0)
        self._hover_animation.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hover_animation.stop()
        self._hover_animation.setStartValue(self._hover_progress)
        self._hover_animation.setEndValue(0.0)
        self._hover_animation.start()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)

        if not painter.isActive():
            return

        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect().adjusted(1, 1, -1, -1)

        path = QPainterPath()
        path.addRoundedRect(rect, self.radius, self.radius)

        painter.setClipPath(path)

        # Graphite glass base.
        base = QLinearGradient(rect.topLeft(), rect.bottomRight())
        base.setColorAt(0.0, QColor("#34363A"))
        base.setColorAt(0.48, QColor("#292C2F"))
        base.setColorAt(1.0, QColor("#222528"))
        painter.fillPath(path, base)

        # Warm frosted reflection.
        reflection = QLinearGradient(
            rect.topLeft(), rect.bottomLeft()
        )
        reflection.setColorAt(0.0, QColor(255, 239, 211, 24))
        reflection.setColorAt(0.30, QColor(255, 239, 211, 7))
        reflection.setColorAt(1.0, QColor(255, 239, 211, 0))
        painter.fillPath(path, reflection)

        # Animated hover warmth.
        if self._hover_progress > 0:
            painter.save()
            painter.setOpacity(0.18 * self._hover_progress)

            hover = QLinearGradient(
                rect.topLeft(), rect.bottomRight()
            )
            hover.setColorAt(0.0, QColor("#C49A68"))
            hover.setColorAt(1.0, QColor("#30343A"))

            painter.fillPath(path, hover)
            painter.restore()

        # Frosted grain.
        painter.save()
        painter.setOpacity(self.texture_strength)
        painter.drawTiledPixmap(rect, self._noise, QPoint(0, 0))
        painter.restore()

        painter.setClipping(False)

        # Champagne glass edge.
        border_alpha = int(45 + 35 * self._hover_progress)
        painter.setPen(
            QPen(QColor(218, 190, 151, border_alpha), 1)
        )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

        # Inner reflection.
        painter.setPen(QPen(QColor(255, 244, 225, 25), 1))
        painter.drawLine(
            rect.left() + self.radius,
            rect.top() + 1,
            rect.right() - self.radius,
            rect.top() + 1,
        )

        painter.end()
