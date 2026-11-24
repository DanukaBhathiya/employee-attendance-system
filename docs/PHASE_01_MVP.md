# Phase 01 MVP

## Goals

1. Register employees and map device IDs (fingerprint user ID or barcode).
2. Register WiFi fingerprint/barcode devices (or use mock).
3. Capture raw in/out punches into SQLite.
4. Show a live attendance log in the desktop UI.
5. Export daily logs to CSV or Excel.

## Screens

| Screen | Purpose |
|--------|---------|
| Employees | Add/edit employees and external device IDs |
| Devices | Configure mock / push / pull devices |
| Live Attendance | Real-time punch list and in/out status |
| Export | Date-range CSV/Excel export |

## Data

- `Employee` — name, code, active flag
- `BiometricEnrollment` — external ID per employee (fingerprint or barcode)
- `Device` — name, type, connection mode, IP/port
- `AttendancePunch` — external ID, timestamp, type, source, linked employee

## Device modes

- **mock** — simulate punches from the Devices screen
- **push** — local HTTP listener receives punches over WiFi
- **pull** — poll device by IP (vendor protocol stub until brand/model known)

## Out of scope for Phase 01

- Shift rules, OT math, manager approvals
- Payroll and payslips
- Vendor-specific SDK beyond adapter stubs
- `.exe` packaging
