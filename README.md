# Chitrakala Attendance & Payroll

Windows desktop app for biometric/barcode attendance capture, live logs, Excel export, and (later) overtime + payroll.

## Stack

- **UI:** Python 3.12 + PySide6 (Qt)
- **Database:** SQLite (local file under `data/`)
- **Devices:** WiFi fingerprint + barcode machines (push listener, pull-by-IP stub, mock device)

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Phase roadmap

| Phase | Focus |
|-------|--------|
| **01 (MVP)** | Employees, devices, raw in/out punches, live log, CSV/Excel export |
| **02** | Shifts, automated hours/OT, late/absence, manager OT approval |
| **03** | Salary calculation, deductions, one-click payroll, payslips |

See [docs/ROADMAP.md](docs/ROADMAP.md), [docs/PHASE_01_MVP.md](docs/PHASE_01_MVP.md), [docs/DEVICE_SETUP.md](docs/DEVICE_SETUP.md), and [TODO.md](TODO.md).

## Project layout

```text
main.py                 # entry point
chitrakala/             # app package (ui, models, services, device adapters)
data/                   # SQLite DB (gitignored)
exports/                # generated reports (gitignored)
docs/                   # roadmap and device setup
```
