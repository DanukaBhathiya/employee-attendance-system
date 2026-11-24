from __future__ import annotations

from datetime import datetime

from chitrakala.integrations.devices.base import DeviceAdapter, PunchEvent, PunchHandler


class MockDevice(DeviceAdapter):
    """Simulate fingerprint/barcode punches without hardware."""

    def __init__(self, on_punch: PunchHandler, device_id: int | None = None) -> None:
        self._on_punch = on_punch
        self._device_id = device_id
        self._running = False

    def start(self) -> None:
        self._running = True

    def stop(self) -> None:
        self._running = False

    def simulate_punch(
        self,
        external_id: str,
        punch_type: str = "in",
        source: str = "mock",
        punched_at: datetime | None = None,
    ) -> PunchEvent:
        if not self._running:
            self.start()
        event = PunchEvent(
            external_id=external_id,
            punched_at=punched_at or datetime.utcnow(),
            punch_type=punch_type,
            source=source,
            device_id=self._device_id,
        )
        self._on_punch(event)
        return event
