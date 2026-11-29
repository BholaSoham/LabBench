
"""Animated illustrative scientific previews."""

import math

from PySide6.QtCore import Qt, QPointF, QTimer
from PySide6.QtGui import QColor, QPainter, QPen, QPainterPath
from PySide6.QtWidgets import QWidget

from labbench.interface.styles.theme import ANIMATION, COLORS


class ScientificPreview(QWidget):
    def __init__(self, mode="projectile", accent=None, parent=None):
        super().__init__(parent)

        self.mode = mode
        self.accent = QColor(
            accent or (
                COLORS["projectile"]
                if mode == "projectile"
                else COLORS["waves"]
            )
        )

        self.phase = 0.0
        self.progress = 0.0

        self.setMinimumHeight(190)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAutoFillBackground(False)

        self.timer = QTimer(self)
        self.timer.setInterval(ANIMATION["preview_interval_ms"])
        self.timer.timeout.connect(self._advance)
        self.timer.start()

    def _advance(self):
        self.phase = (self.phase + 0.012) % (2 * math.pi)

        if self.mode == "projectile":
            self.progress = (self.progress + 0.004) % 1.0

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        try:
            # Clear the complete widget before drawing the next frame.
            painter.setCompositionMode(
                QPainter.CompositionMode.CompositionMode_Source
            )
            painter.fillRect(self.rect(), QColor(0, 0, 0, 0))
            painter.setCompositionMode(
                QPainter.CompositionMode.CompositionMode_SourceOver
            )

            area = self.rect().adjusted(0, 0, 0, 0)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#1C2023"))
            painter.drawRoundedRect(area, 16, 16)

            left = area.left() + 36
            right = area.right() - 18
            top = area.top() + 20
            bottom = area.bottom() - 30

            # Grid: consistently drawn behind the scientific curve.
            grid_pen = QPen(QColor("#777872"), 1)
            grid_pen.setColor(QColor(119, 120, 114, 45))
            painter.setPen(grid_pen)

            for index in range(1, 5):
                x = left + (right - left) * index / 5
                y = top + (bottom - top) * index / 5

                painter.drawLine(QPointF(x, top), QPointF(x, bottom))
                painter.drawLine(QPointF(left, y), QPointF(right, y))

            axis_pen = QPen(QColor(138, 137, 129, 150), 1)
            painter.setPen(axis_pen)
            painter.drawLine(
                QPointF(left, bottom), QPointF(right, bottom)
            )
            painter.drawLine(
                QPointF(left, top), QPointF(left, bottom)
            )

            if self.mode == "projectile":
                self._draw_projectile(
                    painter, left, right, top, bottom
                )
            else:
                self._draw_wave(
                    painter, left, right, top, bottom
                )

        finally:
            painter.end()

    def _draw_projectile(self, painter, left, right, top, bottom):
        width = right - left
        height = bottom - top

        path = QPainterPath()

        for index in range(181):
            t = index / 180
            x = left + width * t
            y = bottom - height * 0.88 * 4 * t * (1 - t)
            point = QPointF(x, y)

            if index == 0:
                path.moveTo(point)
            else:
                path.lineTo(point)

        self._draw_glow(painter, path)

        # Moving marker follows the complete, persistent trajectory.
        t = self.progress
        marker_x = left + width * t
        marker_y = bottom - height * 0.88 * 4 * t * (1 - t)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.accent)
        painter.drawEllipse(
            QPointF(marker_x, marker_y), 4.2, 4.2
        )

    def _draw_wave(self, painter, left, right, top, bottom):
        width = right - left
        mid = (top + bottom) / 2
        amplitude = (bottom - top) * 0.30

        path = QPainterPath()

        for index in range(301):
            t = index / 300
            x = left + width * t
            y = mid - amplitude * math.sin(
                4 * math.pi * t + self.phase
            )
            point = QPointF(x, y)

            if index == 0:
                path.moveTo(point)
            else:
                path.lineTo(point)

        self._draw_glow(painter, path)

    def _draw_glow(self, painter, path):
        glow = QColor(self.accent)
        glow.setAlpha(35)

        painter.setPen(
            QPen(
                glow, 8,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )
        )
        painter.drawPath(path)

        painter.setPen(
            QPen(
                self.accent, 2.2,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )
        )
        painter.drawPath(path)
