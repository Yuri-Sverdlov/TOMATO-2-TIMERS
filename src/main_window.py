import math

from PySide6.QtCore import QLineF, Qt
from PySide6.QtGui import QBrush, QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget,
)

from .clock_face import ClockFaceWidget
from .config_manager import load_config, save_config
from .sound_player import SoundPlayer
from .timer_logic import TimerState
from .timer_widget import TimerWidget

def _make_icon() -> QIcon:
    """Programmatic app icon — red clock circle with green stem."""
    size = 64
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)

    cx, cy, r = 32.0, 32.0, 26.0

    # Outer red circle
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(QColor("#CC2200")))
    p.drawEllipse(int(cx - r), int(cy - r + 6), int(r * 2), int(r * 2))

    # Lighter inner face
    ri = r * 0.82
    p.setBrush(QBrush(QColor("#FF5533")))
    p.drawEllipse(int(cx - ri), int(cy - ri + 6), int(ri * 2), int(ri * 2))

    # White clock hands
    p.setPen(QPen(QColor("white"), 3.0, Qt.SolidLine, Qt.RoundCap))
    # Hour hand ~10 o'clock
    h_a = math.radians(-60)
    p.drawLine(QLineF(cx, cy + 6, cx + r * 0.42 * math.cos(h_a), cy + 6 + r * 0.42 * math.sin(h_a)))
    # Minute hand ~12 o'clock
    m_a = math.radians(-90)
    p.drawLine(QLineF(cx, cy + 6, cx + r * 0.62 * math.cos(m_a), cy + 6 + r * 0.62 * math.sin(m_a)))

    # Center dot
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(QColor("white")))
    p.drawEllipse(int(cx - 3), int(cy + 3), 6, 6)

    # Green stem + leaf
    p.setBrush(QBrush(QColor("#33AA00")))
    p.drawEllipse(26, 0, 12, 12)   # leaf
    p.drawRect(29, 0, 6, 10)        # stem connector

    p.end()
    return QIcon(pix)


_QSS = """
/* ── App background ── */
QMainWindow { background-color: #CCFFCC; }
QWidget { background-color: #CCFFCC; }

/* ── Timer block frame ── */
QFrame#timerBlock {
    background-color: #C8FFC8;
    border: 1px solid #88CC88;
    border-radius: 8px;
}

/* ── Title labels ── */
QLabel#timerTitle {
    color: #226622;
    font-size: 12px;
    font-weight: bold;
    background-color: transparent;
}

/* ── Countdown display ── */
QLabel#countdown {
    color: #009900;
    background-color: transparent;
}

/* ── Field labels ── */
QLabel#fieldLabel {
    color: #333333;
    font-size: 11px;
    background-color: transparent;
}

/* ── Activity input — red border ── */
QSpinBox#actSpin {
    border: 2px solid #CC0000;
    border-radius: 4px;
    color: #000000;
    padding: 3px;
    font-size: 16px;
    background-color: white;
}
QSpinBox#actSpin:disabled { color: #666666; background-color: #F0F0F0; }

/* ── Break input — blue border ── */
QSpinBox#brkSpin {
    border: 2px solid #0000CC;
    border-radius: 4px;
    color: #000000;
    padding: 3px;
    font-size: 16px;
    background-color: white;
}
QSpinBox#brkSpin:disabled { color: #666666; background-color: #F0F0F0; }

/* ── On/Off button — OFF state (grey) ── */
QPushButton#onoffBtn[active="false"] {
    background-color: #AAAAAA;
    border-radius: 28px;
    border: none;
    color: white;
    font-weight: bold;
    font-size: 11px;
}

/* ── On/Off button — ON state (green) ── */
QPushButton#onoffBtn[active="true"] {
    background-color: #00BB00;
    border-radius: 28px;
    border: none;
    color: white;
    font-weight: bold;
    font-size: 11px;
}

/* ── Link button — inactive (grey) ── */
QPushButton#linkBtn[active="false"] {
    background-color: #AAAAAA;
    border-radius: 6px;
    border: none;
    color: white;
    font-weight: bold;
    font-size: 13px;
    padding: 8px 20px;
}

/* ── Link button — active (blue) ── */
QPushButton#linkBtn[active="true"] {
    background-color: #2255CC;
    border-radius: 6px;
    border: none;
    color: white;
    font-weight: bold;
    font-size: 13px;
    padding: 8px 20px;
}
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._cfg = load_config()
        self._sounds = SoundPlayer(self._cfg.get("sounds", {}))
        self._link_active: bool = bool(self._cfg.get("link_active", False))

        self._build_ui()
        self._connect_sounds()
        self._connect_autosave()
        self.setStyleSheet(_QSS)

        if self._link_active:
            self._attach_link_signals()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        self.setWindowTitle("TOMATO-2-TIMERS")
        self.setWindowIcon(_make_icon())
        self.setMinimumWidth(460)

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(0)

        # T1
        self._t1 = TimerWidget(
            "T1",
            self._cfg["t1"]["activity_minutes"],
            self._cfg["t1"]["break_minutes"],
        )
        layout.addWidget(self._t1)

        # Link row
        link_row = QHBoxLayout()
        link_row.setContentsMargins(0, 10, 0, 10)

        clock_l = ClockFaceWidget()
        clock_l.setFixedSize(38, 38)
        link_row.addWidget(clock_l)

        link_row.addStretch()

        self._link_btn = QPushButton("СВЯЗЬ")
        self._link_btn.setObjectName("linkBtn")
        self._link_btn.setCheckable(True)
        self._link_btn.setChecked(self._link_active)
        self._link_btn.setProperty("active", self._link_active)
        link_row.addWidget(self._link_btn)

        link_row.addStretch()

        clock_r = ClockFaceWidget()
        clock_r.setFixedSize(38, 38)
        link_row.addWidget(clock_r)

        layout.addLayout(link_row)

        # T2
        self._t2 = TimerWidget(
            "T2",
            self._cfg["t2"]["activity_minutes"],
            self._cfg["t2"]["break_minutes"],
        )
        layout.addWidget(self._t2)

        self._link_btn.clicked.connect(self._on_link_clicked)

    # ------------------------------------------------------------------
    # Link logic
    # ------------------------------------------------------------------
    def _on_link_clicked(self, checked: bool):
        self._link_active = checked
        self._link_btn.setProperty("active", checked)
        self._link_btn.style().unpolish(self._link_btn)
        self._link_btn.style().polish(self._link_btn)
        self._link_btn.update()

        if checked:
            self._attach_link_signals()
        else:
            self._detach_link_signals()

        # Always reset T2 on every Link press (section 9)
        self._t2.force_reset()
        self._autosave()

    def _attach_link_signals(self):
        self._t1.logic.state_changed.connect(self._on_t1_state_linked)

    def _detach_link_signals(self):
        try:
            self._t1.logic.state_changed.disconnect(self._on_t1_state_linked)
        except RuntimeError:
            pass

    def _on_t1_state_linked(self, state: TimerState):
        if state in (TimerState.OFF, TimerState.BREAK):
            self._t2.force_reset()
        elif state == TimerState.ACTIVITY:
            # Auto-start T2 when T1 begins any activity interval
            if self._t2.logic.state == TimerState.OFF:
                self._t2.logic.start()

    # ------------------------------------------------------------------
    # Sound connections
    # ------------------------------------------------------------------
    def _connect_sounds(self):
        self._t1.logic.interval_finished.connect(
            lambda s: self._sounds.play("t1_activity" if s == TimerState.ACTIVITY else "t1_break")
        )
        self._t2.logic.interval_finished.connect(
            lambda s: self._sounds.play("t2_activity" if s == TimerState.ACTIVITY else "t2_break")
        )

    # ------------------------------------------------------------------
    # Config persistence
    # ------------------------------------------------------------------
    def _connect_autosave(self):
        self._t1.config_changed.connect(self._autosave)
        self._t2.config_changed.connect(self._autosave)

    def _autosave(self):
        self._cfg["t1"]["activity_minutes"] = self._t1.activity_minutes
        self._cfg["t1"]["break_minutes"] = self._t1.break_minutes
        self._cfg["t2"]["activity_minutes"] = self._t2.activity_minutes
        self._cfg["t2"]["break_minutes"] = self._t2.break_minutes
        self._cfg["link_active"] = self._link_active
        save_config(self._cfg)

    def closeEvent(self, event):
        self._autosave()
        super().closeEvent(event)
