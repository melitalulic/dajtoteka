from pathlib import Path

from app.core.database.database import Database
from app.core.device_discovery.sender import UDPSender
from app.core.device_discovery.receiver import UDPReceiver
from app.core.device_discovery.device_manager import DeviceManager
from app.core.model.device import Device
from app.core.settings.settings_manager import SettingsManager


class AppController:

    def __init__(self, data_directory: str | Path = "data"):
        # Local working-directory default; remove this default for production.
        self._data_directory = Path(data_directory)

        # Settings initialization
        self._settings = SettingsManager(self._data_directory)

        # Database initialization
        self._database = Database(
            self._data_directory / "devices.db"
        )

        # Device manager initialization
        self._device_manager = DeviceManager(
            database=self._database,
            own_device_id=self._settings.device_id
        )

        # UDP discovery components
        self._sender: UDPSender | None = None
        self._receiver: UDPReceiver | None = None

    # Discovery lifecycle
    def start_discovery(self) -> None:
        if self._sender is not None or self._receiver is not None:
            return

        receiver = UDPReceiver(
            on_peer_discovered=self._device_manager.on_peer_discovered
        )

        sender = UDPSender(
            device_id=self._settings.device_id,
            device_name=self._settings.device_name
        )

        try:
            receiver.start()
            sender.start()
        except Exception:
            receiver.stop()
            sender.stop()
            raise

        self._receiver = receiver
        self._sender = sender

    def stop_discovery(self) -> None:
        if self._sender is not None:
            self._sender.stop()
            self._sender = None

        if self._receiver is not None:
            self._receiver.stop()
            self._receiver = None

    # Device management
    def get_devices(self) -> list[Device]:
        return self._device_manager.get_devices()

    def get_device(self, device_id: str) -> Device | None:
        return self._device_manager.get_device(device_id)

    def pair_device(self, device_id: str) -> bool:
        return self._device_manager.pair_device(device_id)

    def unpair_device(self, device_id: str) -> bool:
        return self._device_manager.unpair_device(device_id)

    def rename_device(self, device_id: str, name: str) -> bool:
        return self._device_manager.rename_device(device_id, name)
