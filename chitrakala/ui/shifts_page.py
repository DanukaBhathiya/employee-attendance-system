from chitrakala.services.shift_service import ShiftService
from chitrakala.ui.stub_page import StubPage


class ShiftsPage(StubPage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Shifts (Phase 02)",
            ShiftService().message(),
            parent,
        )
