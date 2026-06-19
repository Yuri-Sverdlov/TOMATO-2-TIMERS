from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QSpinBox, QVBoxLayout,
)

from .clock_face import ClockFaceWidget
from .timer_logic import TimerLogic, TimerState


class TimerWidget(QFrame):
    """One timer block (shared layout for T1 and T2)."""

    config_changed = Signal()

    def __init__(self, label: str, activity: int, break_: int, parent=None):
        super().__init__(parent)
        self.setObjectName("timerBlock")
        self.logic = TimerLogic(self)
        self.logic.activity_minutes = activity
        self.logic.break_minutes = break_
        self._build_ui(label)
        self._connect()
        self._apply_off_state()

    # ------------------------------------------------------------------
    # Build UI
    # ------------------------------------------------------------------
    def _build_ui(self, label: str):
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 8, 10, 8)
        root.setSpacing(6)

        # Title
        title = QLabel(f"ТАЙМЕР {label}")
        title.setObjectName("timerTitle")
        title.setAlignment(Qt.AlignCenter)
        root.addWidget(title)

        # Main row: [countdown] [clock] [inputs+button]
        row = QHBoxLayout()
        row.setSpacing(14)
        root.addLayout(row)

        # — Countdown MM:SS
        self._countdown = QLabel()
        self._countdown.setObjectName("countdown")
        self._countdown.setFont(QFont("Consolas", 26, QFont.Bold))
        self._countdown.setAlignment(Qt.AlignCenter)
        self._countdown.setMinimumWidth(90)
        row.addWidget(self._countdown)

        # — Clock face
        clock = ClockFaceWidget()
        clock.setFixedSize(90, 90)
        row.addWidget(clock)

        # — Right panel
        right = QVBoxLayout()
        right.setSpacing(6)
        row.addLayout(right)

        # Input pair
        inputs = QHBoxLayout()
        inputs.setSpacing(10)
        right.addLayout(inputs)

        # Activity column
        act_col = QVBoxLayout()
        act_col.setSpacing(2)
        act_lbl = QLabel("Активность")
        act_lbl.setObjectName("fieldLabel")
        act_lbl.setAlignment(Qt.AlignCenter)
        self._act_spin = QSpinBox()
        self._act_spin.setObjectName("actSpin")
        self._act_spin.setRange(1, 999)
        self._act_spin.setValue(self.logic.activity_minutes)
        self._act_spin.setFixedWidth(70)
        act_col.addWidget(act_lbl)
        act_col.addWidget(self._act_spin)
        inputs.addLayout(act_col)

        # Break column
        brk_col = QVBoxLayout()
        brk_col.setSpacing(2)
        brk_lbl = QLabel("Перерыв")
        brk_lbl.setObjectName("fieldLabel")
        brk_lbl.setAlignment(Qt.AlignCenter)
        self._brk_spin = QSpinBox()
        self._brk_spin.setObjectName("brkSpin")
        self._brk_spin.setRange(0, 999)
        self._brk_spin.setValue(self.logic.break_minutes)
        self._brk_spin.setFixedWidth(70)
        brk_col.addWidget(brk_lbl)
        brk_col.addWidget(self._brk_spin)
        inputs.addLayout(brk_col)

        # On/Off button
        self._btn = QPushButton("On/Off")
        self._btn.setObjectName("onoffBtn")
        self._btn.setCheckable(True)
        self._btn.setFixedSize(56, 56)
        right.addWidget(self._btn, alignment=Qt.AlignHCenter)

    # ------------------------------------------------------------------
    # Signals
    # ------------------------------------------------------------------
    def _connect(self):
        self._btn.clicked.connect(self._on_btn_clicked)
        self._act_spin.valueChanged.connect(self._on_activity_changed)
        self._brk_spin.valueChanged.connect(self._on_break_changed)
        self.logic.tick.connect(self._show_time)
        self.logic.state_changed.connect(self._on_state_changed)

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------
    def _on_btn_clicked(self, checked: bool):
        if checked:
            self.logic.start()
        else:
            self.logic.stop()

    def _on_activity_changed(self, value: int):
        self.logic.activity_minutes = value
        if self.logic.state == TimerState.OFF:
            self._show_time(value * 60)
        self.config_changed.emit()

    def _on_break_changed(self, _value: int):
        self.logic.break_minutes = _value
        self.config_changed.emit()

    def _on_state_changed(self, state: TimerState):
        if state == TimerState.OFF:
            self._apply_off_state()
        else:
            self._apply_on_state()

    def _apply_off_state(self):
        self._btn.setChecked(False)
        self._btn.setProperty("active", False)
        self._act_spin.setEnabled(True)
        self._brk_spin.setEnabled(True)
        self._refresh_btn()
        self._show_time(self.logic.activity_minutes * 60)

    def _apply_on_state(self):
        self._btn.setChecked(True)
        self._btn.setProperty("active", True)
        self._act_spin.setEnabled(False)
        self._brk_spin.setEnabled(False)
        self._refresh_btn()

    def _refresh_btn(self):
        self._btn.style().unpolish(self._btn)
        self._btn.style().polish(self._btn)
        self._btn.update()

    def _show_time(self, seconds: int):
        m, s = divmod(max(0, seconds), 60)
        self._countdown.setText(f"{m:02d}:{s:02d}")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def force_reset(self):
        """Called externally (e.g. by link logic) to reset this timer."""
        self.logic.reset()

    @property
    def activity_minutes(self) -> int:
        return self._act_spin.value()

    @property
    def break_minutes(self) -> int:
        return self._brk_spin.value()
