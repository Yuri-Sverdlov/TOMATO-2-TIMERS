from enum import Enum, auto
from PySide6.QtCore import QObject, Signal, QTimer


class TimerState(Enum):
    OFF = auto()
    ACTIVITY = auto()
    BREAK = auto()


class TimerLogic(QObject):
    state_changed = Signal(object)       # TimerState
    interval_finished = Signal(object)   # TimerState (which interval just ended)
    tick = Signal(int)                   # remaining seconds

    def __init__(self, parent=None):
        super().__init__(parent)
        self.activity_minutes = 25
        self.break_minutes = 5
        self._state = TimerState.OFF
        self._remaining = 0
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_tick)

    @property
    def state(self) -> TimerState:
        return self._state

    def start(self):
        if self._state != TimerState.OFF:
            return
        self._enter_activity()
        self._timer.start()

    def stop(self):
        self._timer.stop()
        self._state = TimerState.OFF
        self.state_changed.emit(self._state)
        self.tick.emit(self.activity_minutes * 60)

    def reset(self):
        """Programmatic reset (used by linked mode); identical behaviour to stop."""
        self._timer.stop()
        self._state = TimerState.OFF
        self.state_changed.emit(self._state)
        self.tick.emit(self.activity_minutes * 60)

    # ------------------------------------------------------------------
    def _enter_activity(self):
        self._state = TimerState.ACTIVITY
        self._remaining = self.activity_minutes * 60
        self.state_changed.emit(self._state)
        self.tick.emit(self._remaining)

    def _enter_break(self):
        self._state = TimerState.BREAK
        self._remaining = self.break_minutes * 60
        self.state_changed.emit(self._state)
        self.tick.emit(self._remaining)

    def _on_tick(self):
        self._remaining -= 1
        self.tick.emit(self._remaining)
        if self._remaining <= 0:
            self._finish_interval()

    def _finish_interval(self):
        finished = self._state
        self.interval_finished.emit(finished)
        if finished == TimerState.ACTIVITY:
            if self.break_minutes > 0:
                self._enter_break()
            else:
                self._enter_activity()
        else:
            self._enter_activity()
