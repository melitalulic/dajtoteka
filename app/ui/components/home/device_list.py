from enum import Enum, auto

from kivy.uix.scrollview import ScrollView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp

from .device_row import DeviceRow
from ..common.divider import Divider
from ...theme import SURFACE, TEXT, TEXT_SECONDARY


class DeviceListState(Enum):
    LOADING = auto()
    EMPTY = auto()
    READY = auto()
    ERROR = auto()


class DeviceList(ScrollView):
    def __init__(self, devices=None, **kwargs):
        super().__init__(**kwargs)

        self.do_scroll_x = False
        self.do_scroll_y = True

        self.state = None

        # Background
        with self.canvas.before:
            self.bg_color = Color(*SURFACE)

            self.bg_rect = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(12)]
            )

        self.bind(
            pos=self.update_background,
            size=self.update_background
        )

        # Container
        self.container = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=dp(12)
        )

        self.container.bind(
            minimum_height=self.container.setter("height")
        )

        self.add_widget(self.container)

        # Initial state
        if devices is None:
            self.set_state(DeviceListState.LOADING)
        else:
            self.set_state(DeviceListState.READY, devices)

    # Background
    def update_background(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    # State management
    def set_state(self, state, devices=None):

        if not isinstance(state, DeviceListState):
            raise ValueError("Invalid DeviceList state")

        if state == DeviceListState.READY:
            devices = list(devices) if devices is not None else []

            if not devices:
                state = DeviceListState.EMPTY

        if self.state == state and state != DeviceListState.READY:
            return

        self.container.clear_widgets()
        self.state = state

        if state == DeviceListState.LOADING:
            self._show_loading()

        elif state == DeviceListState.EMPTY:
            self._show_empty()

        elif state == DeviceListState.READY:
            self._show_devices(devices)

        elif state == DeviceListState.ERROR:
            self._show_error()

    # Ready state
    def _show_devices(self, devices):

        for index, device in enumerate(devices):

            if index > 0:
                self.container.add_widget(Divider())

            self.container.add_widget(
                DeviceRow(device_name=device)
            )

    # Loading state
    def _show_loading(self):
        self._show_message(
            "Searching for devices...",
            "Please wait."
        )

    # Empty state
    def _show_empty(self):
        self._show_message(
            "No devices found",
            "Make sure devices are on the same network."
        )

    # Error state
    def _show_error(self):
        self._show_message(
            "Unable to discover devices",
            "Please check your network connection."
        )

    # Shared message layout
    def _show_message(self, title, description):

        message = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(100),
            spacing=dp(4)
        )

        title_label = Label(
            text=title,
            font_size=sp(18),
            color=TEXT,
            halign="center",
            valign="middle"
        )

        description_label = Label(
            text=description,
            font_size=sp(14),
            color=TEXT_SECONDARY,
            halign="center",
            valign="middle"
        )

        title_label.bind(
            size=title_label.setter("text_size")
        )

        description_label.bind(
            size=description_label.setter("text_size")
        )

        message.add_widget(title_label)
        message.add_widget(description_label)

        self.container.add_widget(message)