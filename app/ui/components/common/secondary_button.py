from .base_button import BaseButton

from ...theme import (
    SECONDARY,
    SECONDARY_HOVER,
    SECONDARY_PRESSED,
    DISABLED,
    TEXT
)


class SecondaryButton(BaseButton):

    normal_color = SECONDARY
    hover_color = SECONDARY_HOVER
    pressed_color = SECONDARY_PRESSED
    disabled_color = DISABLED

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.color = TEXT