from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.metrics import dp, sp

from ..components.common.base_screen import BaseScreen
from ..components.home.device_list import DeviceList, DeviceListState
from ..theme import TEXT


class HomeScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(20),
            spacing=dp(10)
        )

        # Title
        title = Label(
            text="Available devices",
            font_size=sp(24),
            size_hint_y=None,
            color=TEXT,
            height=dp(50)
        )

        layout.add_widget(title)

        # Device list
        self.device_list = DeviceList()

        layout.add_widget(self.device_list)

        # Test data
        devices = [
            "Vid's laptop",
            "Samsung Galaxy",
            "Desktop PC",
            "Lenovo laptop"
        ]

        # Initial state
        self.device_list.set_state(
            DeviceListState.READY,
            devices=devices
        )

        self.add_widget(layout)