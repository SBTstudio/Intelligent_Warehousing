"""纸面背景：细网格 + 极轻等高线。

只负责氛围，不承载业务控件；页面本身透明，让纹理透出来。
"""

from __future__ import annotations

import math

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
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
        painter.fillRect(self.rect(), QColor(COLORS["bg"]))

        # 30px 工程网格
        pen = QPen(QColor(16, 17, 16, 18), 1)
        painter.setPen(pen)
        w, h = self.width(), self.height()
        for x in range(0, w, 30):
            painter.drawLine(x, 0, x, h)
        for y in range(0, h, 30):
            painter.drawLine(0, y, w, y)

        # 右侧低对比等高线
        painter.setPen(QPen(QColor(0, 106, 106, 22), 1))
        for k in range(12):
            path = QPainterPath()
            base = 70 + k * 22
            path.moveTo(w * 0.60, base)
            for i in range(1, 90):
                x = w * 0.60 + i * (w * 0.40 / 90)
                y = base + 18 * math.sin((x + k * 33) / 100) + 7 * math.sin(x / 41 + k)
                path.lineTo(x, y)
            painter.drawPath(path)
        painter.end()
