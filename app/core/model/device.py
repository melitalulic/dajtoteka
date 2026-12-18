from dataclasses import dataclass
from enum import Enum
from typing import Optional


class DeviceStatus(Enum):
    ONLINE = "online"
    AWAY = "away"
    OFFLINE = "offline"


@dataclass(frozen=True)
class Device:
    device_id: str
    device_name: str
    last_seen: float

    custom_name: Optional[str] = None
    ip_address: Optional[str] = None
    is_paired: bool = False
    status: DeviceStatus = DeviceStatus.OFFLINE

    @property
    def display_name(self):
        return self.custom_name or self.device_name
