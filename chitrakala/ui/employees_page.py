from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from chitrakala.core.database import get_session
from chitrakala.services.employee_service import EmployeeService


class EmployeesPage(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._build()
        self.refresh()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        title = QLabel("Employees")
        title.setStyleSheet("font-size: 22px; font-weight: 600;")
        root.addWidget(title)

        form_box = QFormLayout()
        self.code_edit = QLineEdit()
        self.name_edit = QLineEdit()
        self.dept_edit = QLineEdit()
        self.external_edit = QLineEdit()
        self.external_edit.setPlaceholderText("Fingerprint user ID or barcode value")
        self.source_combo = QComboBox()
        self.source_combo.addItems(["fingerprint", "barcode"])
        form_box.addRow("Employee code", self.code_edit)
        form_box.addRow("Full name", self.name_edit)
        form_box.addRow("Department", self.dept_edit)
        form_box.addRow("Device external ID", self.external_edit)
        form_box.addRow("ID source", self.source_combo)
        root.addLayout(form_box)

        buttons = QHBoxLayout()
        add_btn = QPushButton("Add employee")
        add_btn.clicked.connect(self._add_employee)
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh)
        buttons.addWidget(add_btn)
        buttons.addWidget(refresh_btn)
        buttons.addStretch(1)
        root.addLayout(buttons)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Code", "Name", "Department", "Enrollments"]
        )
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        root.addWidget(self.table)

    def refresh(self) -> None:
        with get_session() as session:
            employees = EmployeeService(session).list_employees()
            self.table.setRowCount(0)
            for emp in employees:
                row = self.table.rowCount()
                self.table.insertRow(row)
                enrollments = ", ".join(f"{e.source}:{e.external_id}" for e in emp.enrollments)
                values = [
                    str(emp.id),
                    emp.employee_code,
                    emp.full_name,
                    emp.department or "",
                    enrollments,
                ]
                for col, value in enumerate(values):
                    item = QTableWidgetItem(value)
                    if col == 0:
                        item.setData(Qt.ItemDataRole.UserRole, emp.id)
                    self.table.setItem(row, col, item)

    def _add_employee(self) -> None:
        code = self.code_edit.text().strip()
        name = self.name_edit.text().strip()
        if not code or not name:
            QMessageBox.warning(self, "Missing data", "Employee code and full name are required.")
            return
        try:
            with get_session() as session:
                EmployeeService(session).create_employee(
                    employee_code=code,
                    full_name=name,
                    department=self.dept_edit.text().strip() or None,
                    external_id=self.external_edit.text().strip() or None,
                    source=self.source_combo.currentText(),
                )
            self.code_edit.clear()
            self.name_edit.clear()
            self.dept_edit.clear()
            self.external_edit.clear()
            self.refresh()
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Could not save", str(exc))
