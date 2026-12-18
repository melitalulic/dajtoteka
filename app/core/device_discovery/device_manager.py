
import time
import threading

from dataclasses import replace
from typing import Optional

from app.core.model.device import Device, DeviceStatus
from app.core.database.database import Database
from app.core.device_discovery.receiver import Peer


ONLINE_TIMEOUT = 6.0
OFFLINE_TIMEOUT = 30.0


class DeviceManager:

    def __init__(self, database: Database, own_device_id: str):
        self._database = database
        self._own_device_id = own_device_id

        self._devices: dict[str, Device] = {}
        self._lock = threading.Lock()

        self._load_paired_devices()

    # Initialization

    def _load_paired_devices(self):
        for row in self._database.get_devices():
            device_id, device_name, custom_name, last_seen = row

            self._devices[device_id] = Device(
                device_id=device_id,
                device_name=device_name,
                custom_name=custom_name,
                last_seen=last_seen,
                ip_address=None,
                is_paired=True,
                status=DeviceStatus.OFFLINE
            )

    # UDP discovery

    def on_peer_discovered(self, peer: Peer):
        if peer.device_id == self._own_device_id:
            return

        with self._lock:
            now = time.time()
            existing = self._devices.get(peer.device_id)

            if existing is None:
                self._devices[peer.device_id] = Device(
                    device_id=peer.device_id,
                    device_name=peer.name,
                    ip_address=peer.address,
                    last_seen=now,
                    status=DeviceStatus.ONLINE
                )

            else:
                self._devices[peer.device_id] = replace(
                    existing,
                    device_name=peer.name,
                    ip_address=peer.address,
                    last_seen=now,
                    status=DeviceStatus.ONLINE
                )

                if existing.is_paired:
                    self._database.update_device(
                        peer.device_id,
                        peer.name
                    )

    # Device availability

    def _refresh_devices(self):
        now = time.time()

        for device_id, device in list(self._devices.items()):

            elapsed = now - device.last_seen

            if device.ip_address is None:
                status = DeviceStatus.OFFLINE

            elif elapsed <= ONLINE_TIMEOUT:
                status = DeviceStatus.ONLINE

            elif elapsed <= OFFLINE_TIMEOUT:
                status = DeviceStatus.AWAY

            else:
                status = DeviceStatus.OFFLINE

            if status == DeviceStatus.OFFLINE:
                if not device.is_paired:
                    del self._devices[device_id]
                    continue

                self._devices[device_id] = replace(
                    device,
                    status=status,
                    ip_address=None
                )

            elif status != device.status:
                self._devices[device_id] = replace(
                    device,
                    status=status
                )

    # Public interface

    def get_devices(self) -> list[Device]:
        with self._lock:
            self._refresh_devices()
            return list(self._devices.values())

    def get_device(self, device_id: str) -> Optional[Device]:
        with self._lock:
            self._refresh_devices()
            return self._devices.get(device_id)

    def pair_device(self, device_id: str) -> bool:
        with self._lock:
            self._refresh_devices()
            device = self._devices.get(device_id)

            if device is None or device.is_paired:
                return False

            if device.status != DeviceStatus.ONLINE:
                return False

            self._database.add_device(
                device.device_id,
                device.device_name
            )

            self._devices[device_id] = replace(
                device,
                is_paired=True
            )

            return True

    def unpair_device(self, device_id: str) -> bool:
        with self._lock:
            self._refresh_devices()
            device = self._devices.get(device_id)

            if device is None or not device.is_paired:
                return False

            self._database.delete_device(device_id)

            if device.status == DeviceStatus.OFFLINE:
                del self._devices[device_id]

            else:
                self._devices[device_id] = replace(
                    device,
                    is_paired=False,
                    custom_name=None
                )

            return True

    def rename_device(self, device_id: str, name: str) -> bool:
        name = name.strip()

        if not name:
            return False

        with self._lock:
            device = self._devices.get(device_id)

            if device is None or not device.is_paired:
                return False

            self._database.rename_device(device_id, name)

            self._devices[device_id] = replace(
                device,
                custom_name=name
            )

            return True
