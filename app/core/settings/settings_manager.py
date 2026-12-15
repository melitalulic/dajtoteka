
import json
import uuid
import socket
from pathlib import Path


class SettingsManager:

    def __init__(self, data_directory):
        self._directory = Path(data_directory)
        self._directory.mkdir(parents=True, exist_ok=True)

        self._path = self._directory / "settings.json"
        self._settings = self._load()

    def _load(self):
        if self._path.exists():
            with self._path.open("r", encoding="utf-8") as file:
                return json.load(file)

        settings = {
            "device_id": str(uuid.uuid4()),
            "device_name": socket.gethostname()
        }

        self._save(settings)
        return settings

    def _save(self, settings):
        with self._path.open("w", encoding="utf-8") as file:
            json.dump(settings, file, indent=4)

    @property
    def device_id(self):
        return self._settings["device_id"]

    @property
    def device_name(self):
        return self._settings["device_name"]

    def set_device_name(self, name: str):
        if not name.strip():
            raise ValueError("Device name cannot be empty")

        self._settings["device_name"] = name.strip()
        self._save(self._settings)
