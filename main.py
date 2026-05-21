"""Cyberpunk Desktop Dashboard — particle background, gauges, glass cards."""

import os
import sys
import platform
import time
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QGridLayout, QSystemTrayIcon, QMenu,
)

from styles import STYLE
from widgets import ParticleBackground, CircularGauge, GlassCard

# ── System stats helpers ──

def _cpu_percent():
    try:
        import psutil
        return int(psutil.cpu_percent(interval=0.1))
    except ImportError:
        # Fallback: parse /proc/stat on Linux, else simulate
        if sys.platform == "linux":
            try:
                with open("/proc/stat") as f:
                    fields = list(map(int, f.readline().split()[1:]))
                idle = fields[3]
                total = sum(fields)
                return int((1 - idle / total) * 100)
            except Exception:
                pass
        import random
        return random.randint(20, 55)


def _ram_percent():
    try:
        import psutil
        return int(psutil.virtual_memory().percent)
    except ImportError:
        return 62


def _disk_percent():
    try:
        import psutil
        return int(psutil.disk_usage("/").percent)
    except ImportError:
        return 33


def _uptime_str():
    try:
        import psutil
        secs = time.time() - psutil.boot_time()
    except ImportError:
        secs = 3600 * 2 + 34 * 60
    h, m = int(secs // 3600), int((secs % 3600) // 60)
    return f"{h}h {m}m"


def _task_count():
    try:
        import psutil
        return len(psutil.pids())
    except ImportError:
        return 187


# ── Main window ──

class DashboardWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Cyberpunk Dashboard")
        self.resize(1080, 540)
        self.setMinimumSize(1080, 540)

        self._setup_ui()
        self._setup_tray()
        self._setup_timers()

    # ── UI ──

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        # Base layout over particle background
        root = QVBoxLayout(central)
        root.setContentsMargins(32, 24, 32, 24)
        root.setSpacing(18)

        # ── Header ──
        title_lbl = QLabel(" CYBERPUNK")
        title_lbl.setObjectName("title")
        sub_lbl = QLabel(" SYSTEM  DASHBOARD  v1.0")
        sub_lbl.setObjectName("subtitle")

        header = QVBoxLayout()
        header.setSpacing(2)
        header.addWidget(title_lbl, alignment=Qt.AlignmentFlag.AlignLeft)
        header.addWidget(sub_lbl, alignment=Qt.AlignmentFlag.AlignLeft)
        root.addLayout(header)

        # ── Gauge row ──
        self.gauge_cpu = CircularGauge("CPU")
        self.gauge_ram = CircularGauge("RAM")
        self.gauge_disk = CircularGauge("DISK")

        gauge_row = QHBoxLayout()
        gauge_row.setSpacing(20)
        gauge_row.addStretch()
        gauge_row.addWidget(self._wrap_card(self.gauge_cpu))
        gauge_row.addWidget(self._wrap_card(self.gauge_ram))
        gauge_row.addWidget(self._wrap_card(self.gauge_disk))

        # Clock card
        clock_card = GlassCard()
        clock_inner = QVBoxLayout(clock_card)
        clock_inner.setContentsMargins(12, 10, 12, 10)
        clock_inner.setSpacing(2)
        self.clock_time = QLabel("00:00:00")
        self.clock_time.setObjectName("clockTime")
        self.clock_time.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.clock_date = QLabel("2026-05-20")
        self.clock_date.setObjectName("clockDate")
        self.clock_date.setAlignment(Qt.AlignmentFlag.AlignCenter)
        clock_inner.addStretch()
        clock_inner.addWidget(self.clock_time)
        clock_inner.addWidget(self.clock_date)
        clock_inner.addStretch()
        clock_card.setFixedWidth(240)
        gauge_row.addWidget(clock_card)
        gauge_row.addStretch()
        root.addLayout(gauge_row)

        # ── Info row ──
        info_card = GlassCard()
        info_grid = QGridLayout(info_card)
        info_grid.setContentsMargins(20, 14, 20, 14)
        info_grid.setHorizontalSpacing(48)
        info_grid.setVerticalSpacing(8)

        labels = [("系统运行时间", ""), ("系统进程数", ""), ("系统平台", ""), ("内核版本", "")]
        self.info_values: list[QLabel] = []
        for col, (label, _) in enumerate(labels):
            lbl = QLabel(label)
            lbl.setObjectName("infoLabel")
            info_grid.addWidget(lbl, 0, col, alignment=Qt.AlignmentFlag.AlignCenter)
            val = QLabel("--")
            val.setObjectName("infoValue")
            info_grid.addWidget(val, 1, col, alignment=Qt.AlignmentFlag.AlignCenter)
            self.info_values.append(val)

        root.addWidget(info_card)
        root.addStretch()

        # Particle layer (behind everything)
        self.particles = ParticleBackground(central)
        self.particles.lower()

    @staticmethod
    def _wrap_card(widget: QWidget) -> GlassCard:
        c = GlassCard()
        lay = QVBoxLayout(c)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.addWidget(widget)
        return c

    # ── System tray ──

    def _setup_tray(self):
        # if hasattr(sys, "_MEIPASS"):
        #     base_path = getattr(sys, "_MEIPASS")
        # else:
        #     base_path = os.path.abspath(".")
        # icon = QIcon(os.path.join(base_path, "icon.ico"))
        icon = QIcon("./icon.ico")
        self.setWindowIcon(icon)
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(icon)
        self.tray.setToolTip("Cyberpunk Dashboard")
        menu = QMenu()
        menu.addAction("Show", self.show)
        menu.addAction("Hide", self.hide)
        menu.addSeparator()
        menu.addAction("Exit", self._quit)
        self.tray.setContextMenu(menu)
        self.tray.show()

    def _quit(self):
        self.tray.hide()
        QApplication.quit()

    # ── Timers ──

    def _setup_timers(self):
        # Clock
        self._tick_clock()
        clock_timer = QTimer(self)
        clock_timer.timeout.connect(self._tick_clock)
        clock_timer.start(1000)

        # Stats
        self._tick_stats()
        stats_timer = QTimer(self)
        stats_timer.timeout.connect(self._tick_stats)
        stats_timer.start(1500)

    def _tick_clock(self):
        now = datetime.now()
        self.clock_time.setText(now.strftime("%H:%M:%S"))
        self.clock_date.setText(now.strftime("%Y-%m-%d  %A"))

    def _tick_stats(self):
        self.gauge_cpu.setValue(_cpu_percent())
        self.gauge_ram.setValue(_ram_percent())
        self.gauge_disk.setValue(_disk_percent())

        self.info_values[0].setText(_uptime_str())
        self.info_values[1].setText(str(_task_count()))
        self.info_values[2].setText(platform.system())
        self.info_values[3].setText(platform.release())

    # ── Override resize for particle bg ──

    def resizeEvent(self, a0):
        super().resizeEvent(a0)
        self.particles.setGeometry(0, 0, self.width(), self.height())


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)

    # Dark palette fallback
    style = app.style()
    if style is not None:
        app.setPalette(style.standardPalette())

    window = DashboardWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
