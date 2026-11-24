# Chitrakala TODO

## Phase 01 — Core Attendance (MVP)

- [x] Git repo, README, roadmap, device setup docs
- [x] PySide6 desktop shell + navigation
- [x] SQLite models: Employee, Device, BiometricEnrollment, AttendancePunch
- [x] Device adapters: mock, WiFi push listener, WiFi pull stub
- [x] Employee enrollment + biometric/barcode ID mapping
- [x] Punch ingest + live attendance status
- [x] CSV/Excel export
- [x] UI: Employees, Devices, Live Attendance, Export
- [ ] Confirm fingerprint machine brand/model and wire real pull/push protocol
- [ ] Confirm barcode machine brand/model
- [ ] Optional: USB barcode keyboard-wedge scan field
- [ ] Optional: Windows `.exe` packaging (PyInstaller)

## Phase 02 — Time & Overtime Engine

- [ ] Shift schedule assignments (start/end, grace, late threshold)
- [ ] Assign employees to shifts
- [ ] Auto-calculate regular hours from punches
- [ ] Auto-tag overtime hours
- [ ] Late arrival detection
- [ ] Absence / missed shift detection
- [ ] Manager OT approval workflow (queue + approve/reject)
- [ ] UI: Shifts page (replace stub)
- [ ] UI: Overtime approval page (replace stub)

## Phase 03 — Payroll Calculation

- [ ] Pay rates per employee (base, OT multiplier)
- [ ] Deduction rules (late, absence)
- [ ] Convert verified time/OT → salary
- [ ] One-click company payroll run
- [ ] Payslip generation (PDF/Excel)
- [ ] Admin payroll summary dashboard
- [ ] UI: Payroll page (replace stub)
