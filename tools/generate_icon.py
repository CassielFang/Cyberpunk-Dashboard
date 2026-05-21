"""Generate a 256x256 PNG icon for the Cyberpunk Dashboard."""
import sys
from PyQt6.QtCore import Qt, QRectF, QPointF, QBuffer, QByteArray, QIODevice
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QConicalGradient, QPolygonF, QPixmap
from PyQt6.QtWidgets import QApplication

app = QApplication(sys.argv)

S = 256
pix = QPixmap(S, S)
pix.fill(Qt.GlobalColor.transparent)
qp = QPainter(pix)
qp.setRenderHint(QPainter.RenderHint.Antialiasing)

m = S * 0.12
rect = QRectF(m, m, S - 2 * m, S - 2 * m)
qp.setBrush(QColor(15, 15, 25))
qp.setPen(Qt.PenStyle.NoPen)
qp.drawRoundedRect(rect, S * 0.22, S * 0.22)

rw = S * 0.07
rrect = QRectF(m + rw, m + rw, S - 2 * (m + rw), S - 2 * (m + rw))
grad = QConicalGradient(rrect.center(), 45)
grad.setColorAt(0.0, QColor(0, 240, 255))
grad.setColorAt(0.4, QColor(180, 0, 255))
grad.setColorAt(0.7, QColor(0, 240, 255))
grad.setColorAt(1.0, QColor(0, 240, 255))
pen = QPen(QBrush(grad), rw, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
qp.setPen(pen)
qp.setBrush(Qt.BrushStyle.NoBrush)
qp.drawArc(rrect, 30 * 16, 300 * 16)

cx, cy = S / 2, S / 2
d = S * 0.12
poly = QPolygonF([QPointF(cx, cy - d), QPointF(cx + d, cy), QPointF(cx, cy + d), QPointF(cx - d, cy)])
qp.setBrush(QColor(0, 240, 255))
qp.setPen(Qt.PenStyle.NoPen)
qp.drawPolygon(poly)

qp.end()

# Save as PNG
ba = QByteArray()
buf = QBuffer(ba)
buf.open(QIODevice.OpenModeFlag.WriteOnly)
pix.save(buf, "PNG")
buf.close()

with open("icon.png", "wb") as f:
    f.write(bytes(ba.data()))
print(f"Saved icon.png ({len(ba.data()):,} bytes)")
