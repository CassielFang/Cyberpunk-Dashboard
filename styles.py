"""Cyberpunk neon-dark QSS stylesheet."""

STYLE = """
QWidget {
    background-color: #0a0a0f;
    color: #c8d6e5;
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: 13px;
}

QFrame#card {
    background-color: rgba(18, 18, 30, 0.65);
    border: 1px solid rgba(0, 255, 255, 0.18);
    border-radius: 14px;
    padding: 16px;
}

QLabel#title {
    font-size: 28px;
    font-weight: bold;
    color: #00f0ff;
    letter-spacing: 3px;
}

QLabel#subtitle {
    font-size: 12px;
    color: #576574;
    letter-spacing: 4px;
}

QLabel#gaugeTitle {
    font-size: 11px;
    color: #8395a7;
    letter-spacing: 2px;
}

QLabel#gaugeValue {
    font-size: 22px;
    font-weight: bold;
    color: #ffffff;
}

QLabel#gaugeUnit {
    font-size: 11px;
    color: #576574;
}

QLabel#clockTime {
    font-size: 34px;
    font-weight: bold;
    color: #00f0ff;
    font-family: "Consolas", "Courier New", monospace;
}

QLabel#clockDate {
    font-size: 13px;
    color: #8395a7;
    letter-spacing: 2px;
}

QLabel#infoLabel {
    font-size: 11px;
    color: #576574;
    letter-spacing: 1px;
}

QLabel#infoValue {
    font-size: 13px;
    color: #c8d6e5;
    font-weight: bold;
}
"""
