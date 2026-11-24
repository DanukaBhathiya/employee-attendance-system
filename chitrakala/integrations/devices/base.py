from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Callable


@dataclass(slots=True)
class PunchEvent:
    external_id: str
    punched_at: datetime
    punch_type: str = "unknown"  # in | out | unknown
    source: str = "mock"  # fingerprint | barcode | mock
    device_id: int | None = None


PunchHandler = Callable[[PunchEvent], None]


class DeviceAdapter(ABC):
    """Common interface for fingerprint/barcode device integrations."""

    @abstractmethod
    def start(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def stop(self) -> None:
        raise NotImplementedError
