from __future__ import annotations

from datetime import date

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from chitrakala.core.database import get_session
from chitrakala.punch_bridge import PunchBridge
from chitrakala.services.attendance_service import AttendanceService


class AttendanceLogPage(QWidget):
    def __init__(self, punch_bridge: PunchBridge, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.punch_bridge = punch_bridge
        self.punch_bridge.punch_saved.connect(lambda _pid: self.refresh())
        self._build()
        self.refresh()
        self._timer = QTimer(self)
        self._timer.setInterval(5000)
        self._timer.timeout.connect(self.refresh)
        self._timer.start()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        title = QLabel("Live Attendance Log")
        title.setStyleSheet("font-size: 22px; font-weight: 600;")
        root.addWidget(title)

        toolbar = QHBoxLayout()
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh)
        toolbar.addWidget(refresh_btn)
        toolbar.addStretch(1)
        root.addLayout(toolbar)

        root.addWidget(QLabel("Current status (today)"))
        self.status_table = QTableWidget(0, 5)
        self.status_table.setHorizontalHeaderLabels(
            ["Code", "Name", "Status", "Last punch", "Source"]
        )
        self.status_table.horizontalHeader().setStretchLastSection(True)
        self.status_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        root.addWidget(self.status_table)

        root.addWidget(QLabel("Recent punches"))
        self.punch_table = QTableWidget(0, 6)
        self.punch_table.setHorizontalHeaderLabels(
            ["Time", "Code", "Name", "External ID", "Type", "Source"]
        )
        self.punch_table.horizontalHeader().setStretchLastSection(True)
        self.punch_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        root.addWidget(self.punch_table)

    def refresh(self) -> None:
        today = date.today()
        with get_session() as session:
            service = AttendanceService(session)
            status_rows = service.live_status(day=today)
            punches = service.list_punches(day=today, limit=200)

            self.status_table.setRowCount(0)
            for row_data in status_rows:
                row = self.status_table.rowCount()
                self.status_table.insertRow(row)
                values = [
                    row_data["employee_code"],
                    row_data["full_name"],
                    str(row_data["status"]).upper(),
                    row_data["last_punch_at"].strftime("%Y-%m-%d %H:%M:%S"),
                    row_data["source"],
                ]
                for col, value in enumerate(values):
                    self.status_table.setItem(row, col, QTableWidgetItem(value))

            self.punch_table.setRowCount(0)
            for punch in punches:
                row = self.punch_table.rowCount()
                self.punch_table.insertRow(row)
                values = [
                    punch.punched_at.strftime("%Y-%m-%d %H:%M:%S"),
                    punch.employee.employee_code if punch.employee else "",
                    punch.employee.full_name if punch.employee else "",
                    punch.external_id,
                    punch.punch_type,
                    punch.source,
                ]
                for col, value in enumerate(values):
                    self.punch_table.setItem(row, col, QTableWidgetItem(value))
