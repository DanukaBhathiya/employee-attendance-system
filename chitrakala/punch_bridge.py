from __future__ import annotations

from PySide6.QtCore import QObject, Signal

from chitrakala.core.database import SessionLocal
from chitrakala.integrations.devices.base import PunchEvent
from chitrakala.services.attendance_service import AttendanceService


class PunchBridge(QObject):
    """Thread-safe bridge from device adapters into SQLite + UI refresh."""

    punch_saved = Signal(int)  # punch id
    error = Signal(str)

    def handle_event(self, event: PunchEvent) -> None:
        try:
            session = SessionLocal()
            try:
                punch = AttendanceService(session).ingest_punch(event)
                session.commit()
                punch_id = punch.id
            except Exception:
                session.rollback()
                raise
            finally:
                session.close()
            self.punch_saved.emit(punch_id)
        except Exception as exc:  # noqa: BLE001
            self.error.emit(str(exc))
