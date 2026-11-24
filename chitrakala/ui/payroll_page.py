from chitrakala.services.payroll_service import PayrollService
from chitrakala.ui.stub_page import StubPage


class PayrollPage(StubPage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            "Payroll (Phase 03)",
            PayrollService().message(),
            parent,
        )
