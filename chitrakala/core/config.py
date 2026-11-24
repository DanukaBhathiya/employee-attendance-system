from pathlib import Path

APP_NAME = "Chitrakala Attendance & Payroll"
APP_VERSION = "0.1.0"

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
EXPORTS_DIR = ROOT_DIR / "exports"
DATABASE_PATH = DATA_DIR / "chitrakala.db"

# Default WiFi push listener (office LAN)
PUSH_LISTENER_HOST = "0.0.0.0"
PUSH_LISTENER_PORT = 8080

DATA_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
