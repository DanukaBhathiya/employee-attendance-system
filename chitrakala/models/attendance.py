from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from chitrakala.core.database import Base


class AttendancePunch(Base):
    __tablename__ = "attendance_punches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[int | None] = mapped_column(ForeignKey("devices.id"), nullable=True)
    employee_id: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id"), nullable=True, index=True
    )
    external_id: Mapped[str] = mapped_column(String(128), index=True)
    punched_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    punch_type: Mapped[str] = mapped_column(String(16), default="unknown")  # in|out|unknown
    source: Mapped[str] = mapped_column(String(32), default="mock")  # fingerprint|barcode|mock
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="punches")
