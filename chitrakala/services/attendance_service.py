from __future__ import annotations

from datetime import date, datetime, time

from sqlalchemy import Select, select
from sqlalchemy.orm import Session, joinedload

from chitrakala.integrations.devices.base import PunchEvent
from chitrakala.models import AttendancePunch, BiometricEnrollment, Employee


class AttendanceService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def ingest_punch(self, event: PunchEvent) -> AttendancePunch:
        employee_id = self._resolve_employee_id(event.external_id, event.source)
        punch = AttendancePunch(
            device_id=event.device_id,
            employee_id=employee_id,
            external_id=event.external_id,
            punched_at=event.punched_at,
            punch_type=event.punch_type or "unknown",
            source=event.source or "mock",
        )
        self.session.add(punch)
        self.session.flush()
        return punch

    def list_punches(
        self,
        *,
        day: date | None = None,
        limit: int = 500,
    ) -> list[AttendancePunch]:
        stmt: Select[tuple[AttendancePunch]] = (
            select(AttendancePunch)
            .options(joinedload(AttendancePunch.employee))
            .order_by(AttendancePunch.punched_at.desc())
            .limit(limit)
        )
        if day is not None:
            start = datetime.combine(day, time.min)
            end = datetime.combine(day, time.max)
            stmt = stmt.where(AttendancePunch.punched_at >= start, AttendancePunch.punched_at <= end)
        return list(self.session.scalars(stmt).unique().all())

    def live_status(self, day: date | None = None) -> list[dict]:
        """Return latest punch per employee for the day with inferred in/out status."""
        target = day or date.today()
        punches = self.list_punches(day=target, limit=2000)
        latest: dict[int | str, AttendancePunch] = {}
        for punch in punches:
            key: int | str = punch.employee_id if punch.employee_id is not None else f"ext:{punch.external_id}"
            if key not in latest:
                latest[key] = punch

        rows: list[dict] = []
        for punch in latest.values():
            name = punch.employee.full_name if punch.employee else f"Unknown ({punch.external_id})"
            code = punch.employee.employee_code if punch.employee else ""
            status = punch.punch_type
            if status == "unknown":
                # Odd count of punches today ≈ currently in (simple MVP heuristic).
                count = sum(
                    1
                    for p in punches
                    if (p.employee_id is not None and p.employee_id == punch.employee_id)
                    or (p.employee_id is None and p.external_id == punch.external_id)
                )
                status = "in" if count % 2 == 1 else "out"
            rows.append(
                {
                    "employee_id": punch.employee_id,
                    "employee_code": code,
                    "full_name": name,
                    "external_id": punch.external_id,
                    "status": status,
                    "last_punch_at": punch.punched_at,
                    "source": punch.source,
                }
            )
        rows.sort(key=lambda r: r["full_name"])
        return rows

    def _resolve_employee_id(self, external_id: str, source: str) -> int | None:
        stmt = select(BiometricEnrollment).where(BiometricEnrollment.external_id == external_id)
        enrollment = self.session.scalars(stmt).first()
        if enrollment:
            return enrollment.employee_id
        # Fallback: match employee_code directly (useful for barcode = code).
        employee = self.session.scalars(
            select(Employee).where(Employee.employee_code == external_id)
        ).first()
        return employee.id if employee else None
