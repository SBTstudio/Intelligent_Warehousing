"""深色纸面背景：暖炭黑 + 细网格 + 颗粒 + 微光。

只负责氛围，不承载业务控件；页面透明让纹理透出来。
"""

from __future__ import annotations

import math
import random

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget

from app.ui.theme import COLORS


class PaperRoot(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Root")
        self.setAttribute(Qt.WA_StyledBackground, False)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = self.rect()
        w, h = rect.width(), rect.height()

        # 底：暖炭黑
        painter.fillRect(rect, QColor(COLORS["bg"]))

        # 中央微亮，边缘微暗，避免死平
        gradient = QRadialGradient(
            QPointF(w * 0.5, h * 0.42), max(w, h) * 0.75
        )
        gradient.setColorAt(0.0, QColor(48, 50, 52, 26))
        gradient.setColorAt(0.55, QColor(10, 10, 10, 0))
        gradient.setColorAt(1.0, QColor(8, 8, 8, 40))
        painter.fillRect(rect, gradient)

        # 极细网格
        pen = QPen(QColor(255, 255, 255, 9), 1)
        painter.setPen(pen)
        for x in range(0, w, 30):
            painter.drawLine(x, 0, x, h)
        for y in range(0, h, 30):
            painter.drawLine(0, y, w, y)

        # 右侧低对比等高线，用信号青的微弱残影
        painter.setPen(QPen(QColor(20, 208, 208, 16), 1))
        for k in range(14):
            path = QPainterPath()
            base = 60 + k * 24
            path.moveTo(w * 0.60, base)
            for i in range(1, 90):
                x = w * 0.60 + i * (w * 0.40 / 90)
                y = base + 18 * math.sin((x + k * 33) / 100) + 7 * math.sin(x / 41 + k)
                path.lineTo(x, y)
            painter.drawPath(path)

        # 颗粒：像旧纸/摄影底片，不抢内容
        rng = random.Random(7)
        painter.setPen(QPen(QColor(255, 255, 255, 5), 1))
        for _ in range(1200):
            painter.drawPoint(
                rng.randint(0, max(1, w - 1)),
                rng.randint(0, max(1, h - 1)),
            )
        painter.end()
