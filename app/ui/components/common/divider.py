from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp

from ...theme import BORDER


class Divider(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.size_hint_y = None
        self.height = dp(1)

        with self.canvas:
            Color(*BORDER)

            self.line = Rectangle(
                pos=self.pos,
                size=self.size
            )

        self.bind(
            pos=self.update_line,
            size=self.update_line
        )

    def update_line(self, *args):
        self.line.pos = self.pos
        self.line.size = self.size