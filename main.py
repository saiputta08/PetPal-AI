from pathlib import Path

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.screenmanager import NoTransition

from database.initialize import initialize_database
from screens.dashboard_screen import DashboardScreen
from screens.pet_screen import PetScreen
from screens.ai_screen import AIScreen
from screens.feeding_screen import FeedingScreen
from screens.health_screen import HealthScreen
from screens.vaccination_screen import VaccinationScreen
from screens.medication_screen import MedicationScreen
from screens.appointment_screen import AppointmentScreen
from screens.reminder_screen import ReminderScreen
from utils.widgets import ColoredBox, BrownButton
from utils.theme import (
    APP_NAME, TAGLINE, DARK_BROWN,
    WARM_BROWN, LIGHT_BROWN, WHITE,
    BACKGROUND, TEXT_COLOR
)


BASE_DIR = Path(__file__).resolve().parent

Window.size = (1100, 750)
Window.minimum_width = 900
Window.minimum_height = 650
Window.clearcolor = BACKGROUND


class PlaceholderScreen(Screen):
    """Temporary screen for upcoming features."""

    def __init__(self, title, **kwargs):
        super().__init__(**kwargs)

        layout = ColoredBox(
            bg_color=BACKGROUND,
            orientation="vertical",
            padding=30
        )

        layout.add_widget(Label(
            text=title,
            font_size="32sp",
            bold=True,
            color=TEXT_COLOR
        ))

        layout.add_widget(Label(
            text="Feature under development",
            font_size="18sp",
            color=TEXT_COLOR
        ))

        self.add_widget(layout)


class PetPalApp(App):
    """Main PetPal AI application."""

    def build(self):
        self.title = APP_NAME
        self.icon = str(BASE_DIR / "assets" / "paw_logo.png")
        self.selected_pet_id = None

        initialize_database()

        root = BoxLayout(orientation="vertical")

        # Application header
        header = ColoredBox(
            bg_color=DARK_BROWN,
            orientation="horizontal",
            padding=15,
            spacing=12,
            size_hint_y=None,
            height=80
        )

        header.add_widget(Image(
            source=str(BASE_DIR / "assets" / "paw_logo.png"),
            size_hint_x=None,
            width=48
        ))

        header.add_widget(Label(
            text=APP_NAME,
            font_size="28sp",
            bold=True,
            color=WHITE,
            size_hint_x=None,
            width=180
        ))

        header.add_widget(Label(
            text=TAGLINE,
            font_size="16sp",
            color=WHITE
        ))

        root.add_widget(header)

        # Main application area
        body = BoxLayout(orientation="horizontal")

        sidebar = ColoredBox(
            bg_color=WARM_BROWN,
            orientation="vertical",
            padding=12,
            spacing=8,
            size_hint_x=None,
            width=220
        )

        self.manager = ScreenManager(
            transition=NoTransition()
        )

        self.manager.add_widget(
            DashboardScreen(name="dashboard")
        )

        navigation = [
            ("Dashboard", "dashboard"),
            ("My Pets", "pets"),
            ("Feeding", "feeding"),
            ("Vaccinations", "vaccinations"),
            ("Medications", "medications"),
            ("Health Records", "health"),
            ("Appointments", "appointments"),
            ("Reminders", "reminders"),
            ("AI Assistant", "ai")
        ]

        self.nav_buttons = {}

        for title, screen_name in navigation:
            if screen_name == "pets":
                self.manager.add_widget(
                    PetScreen(name="pets")
                )
            elif screen_name == "feeding":
                self.manager.add_widget(
                    FeedingScreen(name="feeding")
                )
            elif screen_name == "health":
                self.manager.add_widget(
                    HealthScreen(name="health")
                )
            elif screen_name == "ai":
                self.manager.add_widget(
                    AIScreen(name="ai")
                )
            elif screen_name == "vaccinations":
                self.manager.add_widget(
                    VaccinationScreen(name="vaccinations")
                )
            elif screen_name == "medications":
                self.manager.add_widget(
                    MedicationScreen(name="medications")
                )
            elif screen_name == "appointments":
                self.manager.add_widget(
                    AppointmentScreen(name="appointments")
                )
            elif screen_name == "reminders":
                self.manager.add_widget(
                    ReminderScreen(name="reminders")
                )
            elif screen_name != "dashboard":
                self.manager.add_widget(
                    PlaceholderScreen(
                        title=title,
                        name=screen_name
                    )
                )

            button = BrownButton(
                text=title,
                size_hint_y=None,
                height=48
            )

            button.bind(
                on_release=lambda instance, name=screen_name:
                self.navigate(name)
            )

            self.nav_buttons[screen_name] = button
            sidebar.add_widget(button)

        sidebar.add_widget(Label(
            text="PetPal AI | Version 1.0",
            font_size="12sp",
            color=WHITE
        ))

        body.add_widget(sidebar)
        body.add_widget(self.manager)

        root.add_widget(body)

        self.navigate("dashboard")

        return root

    def navigate(self, screen_name):
        """Switch screens and highlight selected navigation."""

        self.manager.current = screen_name

        for name, button in self.nav_buttons.items():
            button.background_color = (
                LIGHT_BROWN
                if name == screen_name
                else WARM_BROWN
            )


if __name__ == "__main__":
    PetPalApp().run()
