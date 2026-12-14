from enum import Enum, auto

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.metrics import dp, sp

from ...theme import TEXT, TEXT_SECONDARY
from ..common.primary_button import PrimaryButton
from ..common.secondary_button import SecondaryButton


class DeviceStatus(Enum):
    ONLINE = auto()
    OFFLINE = auto()


class DeviceRow(BoxLayout):
    def __init__(
        self,
        device_name,
        status=DeviceStatus.ONLINE,
        **kwargs
    ):
        super().__init__(**kwargs)

        self.orientation = "horizontal"
        self.size_hint_y = None
        self.height = dp(70)
        self.padding = dp(10)
        self.spacing = dp(10)

        # Device information
        info = BoxLayout(
            orientation="vertical",
            spacing=dp(2)
        )

        # Device name
        self.name_label = Label(
            text=device_name,
            color=TEXT,
            font_size=sp(16),
            halign="left",
            valign="middle"
        )

        self.name_label.bind(
            size=self.name_label.setter("text_size")
        )

        # Device status
        self.status_label = Label(
            color=TEXT_SECONDARY,
            font_size=sp(12),
            halign="left",
            valign="middle",
            size_hint_y=None,
            height=dp(18)
        )

        self.status_label.bind(
            size=self.status_label.setter("text_size")
        )

        info.add_widget(self.name_label)
        info.add_widget(self.status_label)

        # Rename button
        self.rename_button = SecondaryButton(
            text="Rename",
            size_hint_x=None,
            width=dp(80)
        )

        # Send button
        self.send_button = PrimaryButton(
            text="Send",
            size_hint_x=None,
            width=dp(80)
        )

        self.add_widget(info)
        self.add_widget(self.rename_button)
        self.add_widget(self.send_button)

        # Initial status
        self.set_status(status)

    def set_name(self, name):
        self.name_label.text = name

    def set_status(self, status):

        if not isinstance(status, DeviceStatus):
            raise ValueError("Invalid device status")

        self.status = status

        if status == DeviceStatus.ONLINE:
            self.status_label.text = "Online"
            self.send_button.disabled = False

        elif status == DeviceStatus.OFFLINE:
            self.status_label.text = "Offline"
            self.send_button.disabled = True