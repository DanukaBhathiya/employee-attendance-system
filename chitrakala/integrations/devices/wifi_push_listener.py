from __future__ import annotations

import json
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs

from chitrakala.core.config import PUSH_LISTENER_HOST, PUSH_LISTENER_PORT
from chitrakala.integrations.devices.barcode_parser import parse_barcode_payload
from chitrakala.integrations.devices.base import DeviceAdapter, PunchEvent, PunchHandler


class WifiPushListener(DeviceAdapter):
    """Local HTTP listener that receives punches pushed by WiFi devices."""

    def __init__(
        self,
        on_punch: PunchHandler,
        host: str = PUSH_LISTENER_HOST,
        port: int = PUSH_LISTENER_PORT,
        device_id: int | None = None,
    ) -> None:
        self._on_punch = on_punch
        self._host = host
        self._port = port
        self._device_id = device_id
        self._server: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    @property
    def port(self) -> int:
        return self._port

    @property
    def is_running(self) -> bool:
        return self._server is not None

    def start(self) -> None:
        if self._server is not None:
            return

        on_punch = self._on_punch
        device_id = self._device_id

        class PunchHandlerHTTP(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
                return

            def do_GET(self) -> None:  # noqa: N802
                if self.path.startswith("/iclock"):
                    self._send(200, b"OK")
                else:
                    self._send(200, b"Chitrakala push listener ready")

            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length else b""
                try:
                    event = _parse_push_body(raw, self.headers.get("Content-Type", ""), device_id)
                    on_punch(event)
                    self._send(200, b"OK")
                except Exception as exc:  # noqa: BLE001
                    self._send(400, str(exc).encode("utf-8"))

            def _send(self, code: int, body: bytes) -> None:
                self.send_response(code)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        self._server = ThreadingHTTPServer((self._host, self._port), PunchHandlerHTTP)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._server is None:
            return
        self._server.shutdown()
        self._server.server_close()
        self._server = None
        self._thread = None


def _parse_push_body(raw: bytes, content_type: str, device_id: int | None) -> PunchEvent:
    text = raw.decode("utf-8", errors="ignore").strip()
    payload: dict[str, Any]

    if "application/json" in content_type.lower() or text.startswith("{"):
        payload = json.loads(text or "{}")
    else:
        form = parse_qs(text, keep_blank_values=True)
        payload = {k: v[0] if v else "" for k, v in form.items()}

    source = str(payload.get("source") or "").lower()
    if source == "barcode" or "barcode" in payload or "code" in payload:
        return parse_barcode_payload(payload, device_id=device_id)

    external_id = str(
        payload.get("external_id")
        or payload.get("PIN")
        or payload.get("pin")
        or payload.get("user_id")
        or payload.get("uid")
        or ""
    ).strip()
    if not external_id:
        raise ValueError("Push payload missing employee external_id")

    raw_ts = payload.get("timestamp") or payload.get("punched_at") or payload.get("Time")
    if isinstance(raw_ts, str) and raw_ts:
        try:
            punched_at = datetime.fromisoformat(raw_ts.replace("Z", ""))
        except ValueError:
            punched_at = datetime.utcnow()
    else:
        punched_at = datetime.utcnow()

    punch_type = str(payload.get("punch_type") or payload.get("status") or "unknown").lower()
    if punch_type in {"0", "check-in", "checkin"}:
        punch_type = "in"
    elif punch_type in {"1", "check-out", "checkout"}:
        punch_type = "out"
    elif punch_type not in {"in", "out", "unknown"}:
        punch_type = "unknown"

    return PunchEvent(
        external_id=external_id,
        punched_at=punched_at,
        punch_type=punch_type,
        source=source or "fingerprint",
        device_id=device_id,
    )
