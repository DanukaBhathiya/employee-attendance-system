from __future__ import annotations

import sys

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QMessageBox

from chitrakala.core.config import APP_NAME
from chitrakala.core.database import init_db
from chitrakala.punch_bridge import PunchBridge
from chitrakala.ui.devices_page import PushListenerController
from chitrakala.ui.main_window import MainWindow


def run() -> int:
    init_db()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setFont(QFont("Segoe UI", 10))

    punch_bridge = PunchBridge()
    push_controller = PushListenerController(punch_bridge)

    def _on_error(message: str) -> None:
        QMessageBox.warning(None, "Punch error", message)

    punch_bridge.error.connect(_on_error)

    window = MainWindow(punch_bridge, push_controller)
    window.show()
    return app.exec()
