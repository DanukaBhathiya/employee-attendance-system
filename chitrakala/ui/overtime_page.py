from chitrakala.services.overtime_service import OvertimeService
from chitrakala.ui.stub_page import StubPage


class OvertimePage(StubPage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Overtime (Phase 02)",
            OvertimeService().message(),
            parent,
        )
