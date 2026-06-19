import math

from PySide6.QtCore import QLineF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget


class ClockFaceWidget(QWidget):
    """Static decorative clock face — purely cosmetic, never animates."""

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()
        cx, cy = w / 2.0, h / 2.0
        r = min(w, h) / 2.0 - 3

        # Face background
        painter.setPen(QPen(QColor("#888888"), max(1.0, r * 0.04)))
        painter.setBrush(QBrush(QColor("#F5FFF5")))
        painter.drawEllipse(int(cx - r), int(cy - r), int(r * 2), int(r * 2))

        # 12 hour tick marks
        tick_pen = QPen(QColor("#555555"), max(1.0, r * 0.05))
        painter.setPen(tick_pen)
        for i in range(12):
            angle = math.radians(i * 30 - 90)
            r_outer = r - r * 0.08
            r_inner = r - r * 0.22
            painter.drawLine(QLineF(
                cx + r_outer * math.cos(angle),
                cy + r_outer * math.sin(angle),
                cx + r_inner * math.cos(angle),
                cy + r_inner * math.sin(angle),
            ))

        # Hour hand — fixed at ~10:10 decorative position
        h_angle = math.radians(10 * 30 + 2.0 - 90)
        painter.setPen(QPen(QColor("#333333"), max(2.0, r * 0.12)))
        painter.drawLine(QLineF(cx, cy,
                                cx + r * 0.50 * math.cos(h_angle),
                                cy + r * 0.50 * math.sin(h_angle)))

        # Minute hand — fixed at ~10 minutes (60°)
        m_angle = math.radians(2 * 30 - 90)
        painter.setPen(QPen(QColor("#333333"), max(1.5, r * 0.07)))
        painter.drawLine(QLineF(cx, cy,
                                cx + r * 0.70 * math.cos(m_angle),
                                cy + r * 0.70 * math.sin(m_angle)))

        # Center dot
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(QColor("#333333")))
        dot = max(2, int(r * 0.10))
        painter.drawEllipse(int(cx - dot), int(cy - dot), dot * 2, dot * 2)
