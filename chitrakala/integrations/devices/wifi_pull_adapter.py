from __future__ import annotations

from datetime import datetime

from chitrakala.integrations.devices.base import DeviceAdapter, PunchEvent, PunchHandler


class WifiPullAdapter(DeviceAdapter):
    """
    Poll a WiFi fingerprint/barcode device by IP.

    Vendor-specific TCP/SDK protocol is intentionally stubbed until the
    exact brand/model is confirmed. Sync returns an empty list and updates
    last-attempt metadata via the optional callback.
    """

    def __init__(
        self,
        on_punch: PunchHandler,
        ip_address: str,
        port: int = 4370,
        device_id: int | None = None,
        device_type: str = "fingerprint",
    ) -> None:
        self._on_punch = on_punch
        self.ip_address = ip_address
        self.port = port
        self.device_id = device_id
        self.device_type = device_type
        self._running = False
        self.last_error: str | None = None
        self.last_sync_at: datetime | None = None

    def start(self) -> None:
        self._running = True

    def stop(self) -> None:
        self._running = False

    def sync(self) -> list[PunchEvent]:
        """Attempt a pull sync. Stub: no vendor protocol wired yet."""
        if not self._running:
            self.start()
        self.last_sync_at = datetime.utcnow()
        # Placeholder for vendor protocol (ZKTeco/Suprema/Hikvision/etc.).
        # When implemented, parse device logs into PunchEvent and call on_punch.
        self.last_error = (
            f"Pull adapter stub: no vendor protocol for {self.ip_address}:{self.port}. "
            "Configure brand/model to enable real sync."
        )
        return []

    def test_connection(self) -> tuple[bool, str]:
        """Basic reachability hint; does not speak device protocol yet."""
        import socket

        try:
            with socket.create_connection((self.ip_address, self.port), timeout=2.0):
                return True, f"TCP port open on {self.ip_address}:{self.port}"
        except OSError as exc:
            return False, f"Cannot reach {self.ip_address}:{self.port} ({exc})"
