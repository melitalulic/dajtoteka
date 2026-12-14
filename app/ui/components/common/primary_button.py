from .base_button import BaseButton

from ...theme import (
    PRIMARY,
    PRIMARY_HOVER,
    PRIMARY_PRESSED,
    DISABLED
)

class PrimaryButton(BaseButton):

    normal_color = PRIMARY
    hover_color = PRIMARY_HOVER
    pressed_color = PRIMARY_PRESSED
    disabled_color = DISABLED