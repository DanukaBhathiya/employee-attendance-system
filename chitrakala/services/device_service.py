from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from chitrakala.models import Device


class DeviceService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_devices(self) -> list[Device]:
        stmt = select(Device).order_by(Device.name)
        return list(self.session.scalars(stmt).all())

    def get_device(self, device_id: int) -> Device | None:
        return self.session.get(Device, device_id)

    def create_device(
        self,
        *,
        name: str,
        device_type: str,
        connection_mode: str,
        ip_address: str | None = None,
        port: int | None = None,
        is_enabled: bool = True,
    ) -> Device:
        device = Device(
            name=name.strip(),
            device_type=device_type.strip().lower(),
            connection_mode=connection_mode.strip().lower(),
            ip_address=(ip_address or "").strip() or None,
            port=port,
            is_enabled=is_enabled,
        )
        self.session.add(device)
        self.session.flush()
        return device

    def update_device(
        self,
        device_id: int,
        *,
        name: str | None = None,
        device_type: str | None = None,
        connection_mode: str | None = None,
        ip_address: str | None = None,
        port: int | None = None,
        is_enabled: bool | None = None,
    ) -> Device:
        device = self.session.get(Device, device_id)
        if device is None:
            raise ValueError(f"Device {device_id} not found")
        if name is not None:
            device.name = name.strip()
        if device_type is not None:
            device.device_type = device_type.strip().lower()
        if connection_mode is not None:
            device.connection_mode = connection_mode.strip().lower()
        if ip_address is not None:
            device.ip_address = ip_address.strip() or None
        if port is not None:
            device.port = port
        if is_enabled is not None:
            device.is_enabled = is_enabled
        return device

    def delete_device(self, device_id: int) -> None:
        device = self.session.get(Device, device_id)
        if device is None:
            raise ValueError(f"Device {device_id} not found")
        self.session.delete(device)

    def mark_synced(self, device_id: int, when: datetime | None = None) -> Device:
        device = self.session.get(Device, device_id)
        if device is None:
            raise ValueError(f"Device {device_id} not found")
        device.last_sync_at = when or datetime.utcnow()
        return device
