from __future__ import annotations

from datetime import datetime
from typing import Any

from chitrakala.integrations.devices.base import PunchEvent


def parse_barcode_payload(payload: dict[str, Any], device_id: int | None = None) -> PunchEvent:
    """Normalize common barcode scan payload shapes into a PunchEvent."""
    external_id = str(
        payload.get("external_id")
        or payload.get("barcode")
        or payload.get("code")
        or payload.get("PIN")
        or ""
    ).strip()
    if not external_id:
        raise ValueError("Barcode payload missing external_id/barcode/code")

    raw_ts = payload.get("timestamp") or payload.get("punched_at") or payload.get("time")
    if isinstance(raw_ts, datetime):
        punched_at = raw_ts
    elif isinstance(raw_ts, str) and raw_ts:
        punched_at = datetime.fromisoformat(raw_ts.replace("Z", "+00:00").replace("+00:00", ""))
    else:
        punched_at = datetime.utcnow()

    punch_type = str(payload.get("punch_type") or payload.get("status") or "unknown").lower()
    if punch_type not in {"in", "out", "unknown"}:
        punch_type = "unknown"

    return PunchEvent(
        external_id=external_id,
        punched_at=punched_at,
        punch_type=punch_type,
        source="barcode",
        device_id=device_id,
    )
