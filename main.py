from kivy.config import Config

Config.set("graphics", "width", "390")
Config.set("graphics", "height", "700")

from kivy.app import App
from kivy.uix.label import Label


class PetPalApp(App):

    def build(self):
        return Label(
            text="Welcome to PetPal AI!",
            font_size=24
        )


if __name__ == "__main__":
    PetPalApp().run()