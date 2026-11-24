from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from chitrakala.models import BiometricEnrollment, Employee


class EmployeeService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_employees(self, active_only: bool = False) -> list[Employee]:
        stmt = select(Employee).options(joinedload(Employee.enrollments)).order_by(Employee.full_name)
        if active_only:
            stmt = stmt.where(Employee.is_active.is_(True))
        return list(self.session.scalars(stmt).unique().all())

    def get_employee(self, employee_id: int) -> Employee | None:
        return self.session.get(Employee, employee_id)

    def create_employee(
        self,
        employee_code: str,
        full_name: str,
        department: str | None = None,
        external_id: str | None = None,
        source: str = "fingerprint",
    ) -> Employee:
        employee = Employee(
            employee_code=employee_code.strip(),
            full_name=full_name.strip(),
            department=(department or "").strip() or None,
            is_active=True,
        )
        self.session.add(employee)
        self.session.flush()
        if external_id and external_id.strip():
            self.add_enrollment(employee.id, external_id.strip(), source)
        return employee

    def update_employee(
        self,
        employee_id: int,
        *,
        employee_code: str | None = None,
        full_name: str | None = None,
        department: str | None = None,
        is_active: bool | None = None,
    ) -> Employee:
        employee = self.session.get(Employee, employee_id)
        if employee is None:
            raise ValueError(f"Employee {employee_id} not found")
        if employee_code is not None:
            employee.employee_code = employee_code.strip()
        if full_name is not None:
            employee.full_name = full_name.strip()
        if department is not None:
            employee.department = department.strip() or None
        if is_active is not None:
            employee.is_active = is_active
        return employee

    def add_enrollment(self, employee_id: int, external_id: str, source: str) -> BiometricEnrollment:
        enrollment = BiometricEnrollment(
            employee_id=employee_id,
            external_id=external_id.strip(),
            source=source.strip().lower(),
        )
        self.session.add(enrollment)
        self.session.flush()
        return enrollment

    def find_by_external_id(self, external_id: str, source: str | None = None) -> Employee | None:
        stmt = (
            select(BiometricEnrollment)
            .options(joinedload(BiometricEnrollment.employee))
            .where(BiometricEnrollment.external_id == external_id.strip())
        )
        if source:
            stmt = stmt.where(BiometricEnrollment.source == source.strip().lower())
        enrollment = self.session.scalars(stmt).first()
        return enrollment.employee if enrollment else None
