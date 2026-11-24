from __future__ import annotations

from PySide6.QtWidgets import (
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from chitrakala.core.config import APP_NAME
from chitrakala.punch_bridge import PunchBridge
from chitrakala.ui.attendance_log_page import AttendanceLogPage
from chitrakala.ui.devices_page import DevicesPage, PushListenerController
from chitrakala.ui.employees_page import EmployeesPage
from chitrakala.ui.export_page import ExportPage
from chitrakala.ui.overtime_page import OvertimePage
from chitrakala.ui.payroll_page import PayrollPage
from chitrakala.ui.shifts_page import ShiftsPage


class MainWindow(QMainWindow):
    def __init__(
        self,
        punch_bridge: PunchBridge,
        push_controller: PushListenerController,
    ) -> None:
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1100, 720)

        container = QWidget()
        self.setCentralWidget(container)
        layout = QHBoxLayout(container)

        self.nav = QListWidget()
        self.nav.setFixedWidth(200)
        self.nav.setStyleSheet(
            "QListWidget { background: #1f2a33; color: #f4f7fa; border: none; font-size: 14px; }"
            "QListWidget::item { padding: 12px 14px; }"
            "QListWidget::item:selected { background: #2f6fed; }"
        )
        layout.addWidget(self.nav)

        self.stack = QStackedWidget()
        layout.addWidget(self.stack, stretch=1)

        pages = [
            ("Employees", EmployeesPage()),
            ("Devices", DevicesPage(punch_bridge, push_controller)),
            ("Live Attendance", AttendanceLogPage(punch_bridge)),
            ("Export", ExportPage()),
            ("Shifts", ShiftsPage()),
            ("Overtime", OvertimePage()),
            ("Payroll", PayrollPage()),
        ]
        for label, page in pages:
            self.nav.addItem(QListWidgetItem(label))
            self.stack.addWidget(page)

        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav.setCurrentRow(0)

        # Keep references for shutdown.
        self.push_controller = push_controller

    def closeEvent(self, event) -> None:  # noqa: N802
        self.push_controller.stop()
        super().closeEvent(event)
