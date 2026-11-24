from __future__ import annotations

import csv
from datetime import date, datetime, time
from pathlib import Path

from openpyxl import Workbook
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from chitrakala.core.config import EXPORTS_DIR
from chitrakala.models import AttendancePunch


class ExportService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def punches_for_range(self, start: date, end: date) -> list[AttendancePunch]:
        start_dt = datetime.combine(start, time.min)
        end_dt = datetime.combine(end, time.max)
        stmt = (
            select(AttendancePunch)
            .options(joinedload(AttendancePunch.employee))
            .where(AttendancePunch.punched_at >= start_dt, AttendancePunch.punched_at <= end_dt)
            .order_by(AttendancePunch.punched_at.asc())
        )
        return list(self.session.scalars(stmt).unique().all())

    def export_csv(self, start: date, end: date, path: Path | None = None) -> Path:
        punches = self.punches_for_range(start, end)
        out = path or EXPORTS_DIR / f"attendance_{start.isoformat()}_{end.isoformat()}.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(
                [
                    "punched_at",
                    "employee_code",
                    "full_name",
                    "external_id",
                    "punch_type",
                    "source",
                    "device_id",
                ]
            )
            for punch in punches:
                writer.writerow(
                    [
                        punch.punched_at.isoformat(sep=" ", timespec="seconds"),
                        punch.employee.employee_code if punch.employee else "",
                        punch.employee.full_name if punch.employee else "",
                        punch.external_id,
                        punch.punch_type,
                        punch.source,
                        punch.device_id or "",
                    ]
                )
        return out

    def export_excel(self, start: date, end: date, path: Path | None = None) -> Path:
        punches = self.punches_for_range(start, end)
        out = path or EXPORTS_DIR / f"attendance_{start.isoformat()}_{end.isoformat()}.xlsx"
        out.parent.mkdir(parents=True, exist_ok=True)
        wb = Workbook()
        ws = wb.active
        ws.title = "Attendance"
        ws.append(
            [
                "Punched At",
                "Employee Code",
                "Full Name",
                "External ID",
                "Punch Type",
                "Source",
                "Device ID",
            ]
        )
        for punch in punches:
            ws.append(
                [
                    punch.punched_at.isoformat(sep=" ", timespec="seconds"),
                    punch.employee.employee_code if punch.employee else "",
                    punch.employee.full_name if punch.employee else "",
                    punch.external_id,
                    punch.punch_type,
                    punch.source,
                    punch.device_id or "",
                ]
            )
        wb.save(out)
        return out
