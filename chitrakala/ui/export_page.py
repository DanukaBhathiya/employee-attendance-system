from __future__ import annotations

from datetime import date
from pathlib import Path

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDateEdit,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from chitrakala.core.config import EXPORTS_DIR
from chitrakala.core.database import get_session
from chitrakala.services.export_service import ExportService


class ExportPage(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._build()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        title = QLabel("CSV / Excel Export")
        title.setStyleSheet("font-size: 22px; font-weight: 600;")
        root.addWidget(title)

        form = QFormLayout()
        self.start_date = QDateEdit(QDate.currentDate())
        self.start_date.setCalendarPopup(True)
        self.end_date = QDateEdit(QDate.currentDate())
        self.end_date.setCalendarPopup(True)
        form.addRow("Start date", self.start_date)
        form.addRow("End date", self.end_date)
        root.addLayout(form)

        buttons = QHBoxLayout()
        csv_btn = QPushButton("Export CSV")
        csv_btn.clicked.connect(lambda: self._export("csv"))
        xlsx_btn = QPushButton("Export Excel")
        xlsx_btn.clicked.connect(lambda: self._export("xlsx"))
        buttons.addWidget(csv_btn)
        buttons.addWidget(xlsx_btn)
        buttons.addStretch(1)
        root.addLayout(buttons)

        hint = QLabel(f"Default export folder: {EXPORTS_DIR}")
        hint.setStyleSheet("color: #555;")
        root.addWidget(hint)
        root.addStretch(1)

    def _export(self, fmt: str) -> None:
        start = date(
            self.start_date.date().year(),
            self.start_date.date().month(),
            self.start_date.date().day(),
        )
        end = date(
            self.end_date.date().year(),
            self.end_date.date().month(),
            self.end_date.date().day(),
        )
        if end < start:
            QMessageBox.warning(self, "Invalid range", "End date must be on or after start date.")
            return

        suffix = "csv" if fmt == "csv" else "xlsx"
        default_name = f"attendance_{start.isoformat()}_{end.isoformat()}.{suffix}"
        filter_name = "CSV (*.csv)" if fmt == "csv" else "Excel (*.xlsx)"
        path_str, _ = QFileDialog.getSaveFileName(
            self,
            "Save export",
            str(EXPORTS_DIR / default_name),
            filter_name,
        )
        if not path_str:
            return

        path = Path(path_str)
        try:
            with get_session() as session:
                service = ExportService(session)
                if fmt == "csv":
                    out = service.export_csv(start, end, path=path)
                else:
                    out = service.export_excel(start, end, path=path)
            QMessageBox.information(self, "Export complete", f"Saved to:\n{out}")
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Export failed", str(exc))
