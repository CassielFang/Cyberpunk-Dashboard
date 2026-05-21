"""Custom painted widgets: particle background, circular gauge, neon card."""

import math
import random
from PyQt6.QtCore import Qt, QTimer, QRectF
from PyQt6.QtGui import QPainter, QColor, QRadialGradient, QPen, QFont, QLinearGradient, QConicalGradient, QBrush
from PyQt6.QtWidgets import QWidget, QFrame, QVBoxLayout, QLabel


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "radius", "opacity", "color", "max_opacity")

    def __init__(self, w, h):
        self.x = random.uniform(0, w)
        self.y = random.uniform(0, h)
        self.vx = random.uniform(-0.4, 0.4)
        self.vy = random.uniform(-0.4, 0.4)
        self.radius = random.uniform(1.5, 3.5)
        self.max_opacity = random.uniform(0.25, 0.75)
        self.opacity = self.max_opacity
        hue = random.choice([185, 190, 195, 280, 290, 300])
        self.color = QColor()
        self.color.setHsv(hue, 200, 255)

    def update(self, w, h):
        self.x += self.vx
        self.y += self.vy
        if self.x < 0 or self.x > w:
            self.vx *= -1
            self.x = max(0, min(w, self.x))
        if self.y < 0 or self.y > h:
            self.vy *= -1
            self.y = max(0, min(h, self.y))
        self.opacity += random.uniform(-0.012, 0.012)
        self.opacity = max(0.15, min(self.max_opacity, self.opacity))


class ParticleBackground(QWidget):
    """Animated floating particle field with connection lines."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.particles = []
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(30)

    def _ensure_particles(self):
        target = 55
        w, h = self.width(), self.height()
        if w <= 0 or h <= 0:
            return
        while len(self.particles) < target:
            self.particles.append(Particle(w, h))

    def _tick(self):
        w, h = self.width(), self.height()
        if w <= 0 or h <= 0:
            return
        self._ensure_particles()
        for p in self.particles:
            p.update(w, h)
        self.particles = self.particles[:55]
        self.update()

    def paintEvent(self, a0):
        qp = QPainter(self)
        qp.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        if w <= 0 or h <= 0:
            return

        # Particle glow
        for p in self.particles:
            c = QColor(p.color)
            c.setAlphaF(p.opacity)
            # Outer glow
            glow = QRadialGradient(p.x, p.y, p.radius * 4)
            glow_c = QColor(c)
            glow_c.setAlphaF(p.opacity * 0.3)
            glow.setColorAt(0, glow_c)
            glow.setColorAt(1, QColor(0, 0, 0, 0))
            qp.setBrush(QBrush(glow))
            qp.setPen(Qt.PenStyle.NoPen)
            qp.drawEllipse(QRectF(p.x - p.radius * 4, p.y - p.radius * 4, p.radius * 8, p.radius * 8))
            # Core
            qp.setBrush(c)
            qp.drawEllipse(QRectF(p.x - p.radius, p.y - p.radius, p.radius * 2, p.radius * 2))

        # Connection lines
        max_dist = 140
        for i, a in enumerate(self.particles):
            for b in self.particles[i + 1:]:
                dx, dy = a.x - b.x, a.y - b.y
                d = math.hypot(dx, dy)
                if d < max_dist:
                    alpha = (1 - d / max_dist) * 0.18
                    c = QColor(a.color)
                    c.setAlphaF(alpha)
                    pen = QPen(c, 0.5)
                    qp.setPen(pen)
                    qp.drawLine(int(a.x), int(a.y), int(b.x), int(b.y))

        qp.end()


class CircularGauge(QWidget):
    """Circular progress gauge with glow ring and center text."""

    def __init__(self, title="CPU", parent=None):
        super().__init__(parent)
        self._title = title
        self._value = 0
        self._target = 0
        self._anim = QTimer(self)
        self._anim.timeout.connect(self._smooth)
        self._anim.start(35)
        self.setMinimumSize(150, 150)

    def setValue(self, v: int):
        self._target = max(0, min(100, v))

    def value(self) -> int:
        return int(self._value)

    def _smooth(self):
        diff = self._target - self._value
        if abs(diff) < 1:
            self._value = self._target
            return
        self._value += diff * 0.15
        self.update()

    def paintEvent(self, a0):
        qp = QPainter(self)
        qp.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        r = min(w, h) / 2 - 12
        pen_w = 10

        # Background ring
        bg_pen = QPen(QColor(30, 30, 45), pen_w, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        qp.setPen(bg_pen)
        qp.drawArc(QRectF(cx - r, cy - r, r * 2, r * 2), 120 * 16, 300 * 16)

        # Glow ring (value)
        val = self._value / 100.0
        span = int(val * 300 * 16)
        # Glow layers
        for layer, width, alpha in [(3, pen_w + 6, 0.12), (2, pen_w + 3, 0.22), (1, pen_w, 1.0)]:
            c = self._color_at(val)
            if layer > 1:
                c.setAlphaF(alpha)
            pen = QPen(c, width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
            qp.setPen(pen)
            qp.drawArc(QRectF(cx - r, cy - r, r * 2, r * 2), 120 * 16, span)

        # Center text — positioned relative to ring center so it stays
        # centered when the widget is stretched in either axis.
        qp.setPen(QColor(255, 255, 255))
        font = QFont("Segoe UI", 20, QFont.Weight.Bold)
        qp.setFont(font)
        qp.drawText(QRectF(0, cy - 20, w, 30), Qt.AlignmentFlag.AlignCenter, f"{int(self._value)}")

        qp.setPen(QColor(87, 101, 116))
        font2 = QFont("Segoe UI", 9)
        qp.setFont(font2)
        qp.drawText(QRectF(0, cy + 2, w, 18), Qt.AlignmentFlag.AlignCenter, self._title)

        qp.end()

    def _color_at(self, ratio):
        """Cyan (low) → Yellow (mid) → Magenta (high)."""
        if ratio < 0.5:
            t = ratio * 2
            return QColor(
                int(0 + t * 255),
                int(240 - t * 40),
                int(255 - t * 100),
            )
        else:
            t = (ratio - 0.5) * 2
            return QColor(
                int(255 - t * 55),
                int(200 - t * 200),
                int(155 + t * 100),
            )


class GlassCard(QFrame):
    """Frameless card with glassmorphism style. Callers must set their own layout."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setStyleSheet("""
            QFrame#card {
                background-color: rgba(18, 18, 30, 0.65);
                border: 1px solid rgba(0, 240, 255, 0.15);
                border-radius: 14px;
                padding: 14px;
            }
        """)
