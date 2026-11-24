from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from chitrakala.core.config import PUSH_LISTENER_PORT
from chitrakala.core.database import get_session
from chitrakala.integrations.devices.mock_device import MockDevice
from chitrakala.integrations.devices.wifi_pull_adapter import WifiPullAdapter
from chitrakala.punch_bridge import PunchBridge
from chitrakala.services.device_service import DeviceService


class DevicesPage(QWidget):
    def __init__(
        self,
        punch_bridge: PunchBridge,
        push_controller: "PushListenerController",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.punch_bridge = punch_bridge
        self.push_controller = push_controller
        self._build()
        self.refresh()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        title = QLabel("Devices")
        title.setStyleSheet("font-size: 22px; font-weight: 600;")
        root.addWidget(title)

        self.listener_status = QLabel()
        root.addWidget(self.listener_status)

        form = QFormLayout()
        self.name_edit = QLineEdit()
        self.type_combo = QComboBox()
        self.type_combo.addItems(["fingerprint", "barcode"])
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["mock", "push", "pull"])
        self.ip_edit = QLineEdit()
        self.ip_edit.setPlaceholderText("e.g. 192.168.1.201")
        self.port_spin = QSpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(4370)
        form.addRow("Name", self.name_edit)
        form.addRow("Type", self.type_combo)
        form.addRow("Connection", self.mode_combo)
        form.addRow("IP address", self.ip_edit)
        form.addRow("Port", self.port_spin)
        root.addLayout(form)

        row = QHBoxLayout()
        add_btn = QPushButton("Add device")
        add_btn.clicked.connect(self._add_device)
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh)
        start_push_btn = QPushButton("Start push listener")
        start_push_btn.clicked.connect(self._start_push)
        stop_push_btn = QPushButton("Stop push listener")
        stop_push_btn.clicked.connect(self._stop_push)
        mock_btn = QPushButton("Simulate mock punch")
        mock_btn.clicked.connect(self._simulate_mock)
        sync_btn = QPushButton("Sync selected (pull)")
        sync_btn.clicked.connect(self._sync_pull)
        test_btn = QPushButton("Test selected (pull)")
        test_btn.clicked.connect(self._test_pull)
        for btn in (
            add_btn,
            refresh_btn,
            start_push_btn,
            stop_push_btn,
            mock_btn,
            sync_btn,
            test_btn,
        ):
            row.addWidget(btn)
        root.addLayout(row)

        self.mock_external = QLineEdit()
        self.mock_external.setPlaceholderText("External ID for mock punch (e.g. 1001)")
        self.mock_type = QComboBox()
        self.mock_type.addItems(["in", "out", "unknown"])
        mock_row = QHBoxLayout()
        mock_row.addWidget(QLabel("Mock punch ID"))
        mock_row.addWidget(self.mock_external)
        mock_row.addWidget(QLabel("Type"))
        mock_row.addWidget(self.mock_type)
        root.addLayout(mock_row)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Name", "Type", "Mode", "IP", "Port", "Last sync"]
        )
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        root.addWidget(self.table)
        self._update_listener_label()

    def _update_listener_label(self) -> None:
        if self.push_controller.is_running:
            self.listener_status.setText(
                f"Push listener: RUNNING on port {self.push_controller.port}"
            )
        else:
            self.listener_status.setText(
                f"Push listener: stopped (default port {PUSH_LISTENER_PORT})"
            )

    def refresh(self) -> None:
        with get_session() as session:
            devices = DeviceService(session).list_devices()
            self.table.setRowCount(0)
            for device in devices:
                row = self.table.rowCount()
                self.table.insertRow(row)
                values = [
                    str(device.id),
                    device.name,
                    device.device_type,
                    device.connection_mode,
                    device.ip_address or "",
                    str(device.port or ""),
                    device.last_sync_at.isoformat(sep=" ", timespec="seconds")
                    if device.last_sync_at
                    else "",
                ]
                for col, value in enumerate(values):
                    item = QTableWidgetItem(value)
                    if col == 0:
                        item.setData(Qt.ItemDataRole.UserRole, device.id)
                    self.table.setItem(row, col, item)
        self._update_listener_label()

    def _selected_device_id(self) -> int | None:
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return None
        item = self.table.item(rows[0].row(), 0)
        return int(item.data(Qt.ItemDataRole.UserRole)) if item else None

    def _add_device(self) -> None:
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing data", "Device name is required.")
            return
        mode = self.mode_combo.currentText()
        ip = self.ip_edit.text().strip() or None
        port = self.port_spin.value()
        if mode == "pull" and not ip:
            QMessageBox.warning(self, "Missing IP", "Pull devices need an IP address.")
            return
        try:
            with get_session() as session:
                DeviceService(session).create_device(
                    name=name,
                    device_type=self.type_combo.currentText(),
                    connection_mode=mode,
                    ip_address=ip,
                    port=port if mode in {"pull", "push"} else None,
                )
            self.name_edit.clear()
            self.refresh()
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Could not save", str(exc))

    def _start_push(self) -> None:
        try:
            self.push_controller.start()
            self._update_listener_label()
            QMessageBox.information(
                self,
                "Push listener",
                f"Listening on port {self.push_controller.port}. "
                "Point the WiFi device server URL to this PC.",
            )
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Listener error", str(exc))

    def _stop_push(self) -> None:
        self.push_controller.stop()
        self._update_listener_label()

    def _simulate_mock(self) -> None:
        external_id = self.mock_external.text().strip()
        if not external_id:
            QMessageBox.warning(self, "Missing ID", "Enter an external ID for the mock punch.")
            return
        device_id = self._selected_device_id()
        mock = MockDevice(self.punch_bridge.handle_event, device_id=device_id)
        mock.start()
        source = "mock"
        if device_id is not None:
            with get_session() as session:
                device = DeviceService(session).get_device(device_id)
                if device:
                    source = device.device_type if device.device_type in {"fingerprint", "barcode"} else "mock"
        mock.simulate_punch(
            external_id=external_id,
            punch_type=self.mock_type.currentText(),
            source=source,
        )
        QMessageBox.information(self, "Mock punch", f"Simulated punch for {external_id}.")

    def _sync_pull(self) -> None:
        device_id = self._selected_device_id()
        if device_id is None:
            QMessageBox.warning(self, "Select device", "Select a pull device row first.")
            return
        with get_session() as session:
            device = DeviceService(session).get_device(device_id)
            if device is None or device.connection_mode != "pull":
                QMessageBox.warning(self, "Not a pull device", "Select a device with mode=pull.")
                return
            adapter = WifiPullAdapter(
                on_punch=self.punch_bridge.handle_event,
                ip_address=device.ip_address or "",
                port=device.port or 4370,
                device_id=device.id,
                device_type=device.device_type,
            )
            adapter.start()
            events = adapter.sync()
            DeviceService(session).mark_synced(device.id)
        self.refresh()
        msg = adapter.last_error or f"Synced {len(events)} punch(es)."
        QMessageBox.information(self, "Pull sync", msg)

    def _test_pull(self) -> None:
        device_id = self._selected_device_id()
        if device_id is None:
            QMessageBox.warning(self, "Select device", "Select a pull device row first.")
            return
        with get_session() as session:
            device = DeviceService(session).get_device(device_id)
            if device is None:
                return
            adapter = WifiPullAdapter(
                on_punch=self.punch_bridge.handle_event,
                ip_address=device.ip_address or "",
                port=device.port or 4370,
                device_id=device.id,
                device_type=device.device_type,
            )
            ok, message = adapter.test_connection()
        if ok:
            QMessageBox.information(self, "Connection test", message)
        else:
            QMessageBox.warning(self, "Connection test", message)


class PushListenerController:
    """Owns the shared WifiPushListener lifecycle for the desktop app."""

    def __init__(self, punch_bridge: PunchBridge, port: int = PUSH_LISTENER_PORT) -> None:
        self._bridge = punch_bridge
        self._port = port
        self._listener = None

    @property
    def port(self) -> int:
        return self._port

    @property
    def is_running(self) -> bool:
        return self._listener is not None and self._listener.is_running

    def start(self) -> None:
        if self.is_running:
            return
        from chitrakala.integrations.devices.wifi_push_listener import WifiPushListener

        self._listener = WifiPushListener(
            on_punch=self._bridge.handle_event,
            port=self._port,
        )
        self._listener.start()

    def stop(self) -> None:
        if self._listener is not None:
            self._listener.stop()
            self._listener = None
