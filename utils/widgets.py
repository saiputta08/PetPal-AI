from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button

from utils.theme import WHITE, WARM_BROWN


class ColoredBox(BoxLayout):
    """Reusable layout with a background color."""

    def __init__(self, bg_color=WHITE, rounded=False, **kwargs):
        super().__init__(**kwargs)

        with self.canvas.before:
            Color(*bg_color)

            if rounded:
                self.background = RoundedRectangle(
                    pos=self.pos,
                    size=self.size,
                    radius=[12]
                )
            else:
                self.background = Rectangle(
                    pos=self.pos,
                    size=self.size
                )

        self.bind(
            pos=self.update_background,
            size=self.update_background
        )

    def update_background(self, *args):
        self.background.pos = self.pos
        self.background.size = self.size


class BrownButton(Button):
    """Reusable brown application button."""

    def __init__(self, **kwargs):
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_color", WARM_BROWN)
        kwargs.setdefault("color", WHITE)
        kwargs.setdefault("font_size", "15sp")

        super().__init__(**kwargs)
