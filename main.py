import sys
import traceback
from pathlib import Path

from PySide6.QtWidgets import QApplication

from src.main_window import MainWindow, _make_icon


def _excepthook(exc_type, exc_value, exc_tb):
    """Write unhandled exceptions to error.log (visible even with pythonw)."""
    log = Path(__file__).parent / "error.log"
    with log.open("w", encoding="utf-8") as fh:
        traceback.print_exception(exc_type, exc_value, exc_tb, file=fh)
    sys.__excepthook__(exc_type, exc_value, exc_tb)


sys.excepthook = _excepthook


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("TOMATO-2-TIMERS")
    app.setStyle("Fusion")
    app.setWindowIcon(_make_icon())

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
