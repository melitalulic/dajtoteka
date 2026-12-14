from kivy.uix.button import Button
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.core.window import Window

class BaseButton(Button):

    normal_color = (1, 1, 1, 1)
    hover_color = (0.9, 0.9, 0.9, 1)
    pressed_color = (0.8, 0.8, 0.8, 1)
    disabled_color = (0.7, 0.7, 0.7, 1)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.background_normal = ""
        self.background_down = ""
        self.background_disabled_normal = ""
        self.background_disabled_down = ""
        self.background_color = (0, 0, 0, 0)

        with self.canvas.before:
            self.bg_color = Color(*self.normal_color)
            
            self.bg_rect = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(8)]
            )

        self.bind(
            pos=self.update_background,
            size=self.update_background
        )

        self.hovered = False

        Window.bind(mouse_pos=self.on_mouse_pos)

        self.bind(
            state=self.update_color,
            disabled=self.update_color
        )

        self.update_color()

    def update_background(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    def on_mouse_pos(self, window, pos):
        if not self.get_root_window():
            return

        hovered = self.collide_point(
            *self.to_widget(*pos)
        )

        if hovered != self.hovered:
            self.hovered = hovered
            self.update_color()

    def update_color(self, *args):   
        if self.disabled:
            self.bg_color.rgba = self.disabled_color

        elif self.state == "down":
            self.bg_color.rgba = self.pressed_color

        elif self.hovered:
            self.bg_color.rgba = self.hover_color

        else:
            self.bg_color.rgba = self.normal_color