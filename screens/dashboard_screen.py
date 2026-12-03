from kivy.uix.label import Label
from kivy.uix.gridlayout import GridLayout
from kivy.uix.screenmanager import Screen

from utils.widgets import ColoredBox
from utils.theme import (
    WHITE, BACKGROUND, TEXT_COLOR,
    MUTED_TEXT, BEIGE, DARK_BROWN
)
from services.pet_service import PetService
from database.connection import get_connection
from contextlib import closing
from datetime import datetime


class DashboardScreen(Screen):
    """Main PetPal AI dashboard."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.service = PetService()

        layout = ColoredBox(
            bg_color=BACKGROUND,
            orientation="vertical",
            padding=25,
            spacing=15
        )

        layout.add_widget(Label(
            text="Dashboard",
            font_size="30sp",
            bold=True,
            color=TEXT_COLOR,
            size_hint_y=None,
            height=55
        ))

        layout.add_widget(Label(
            text="Welcome to your personal pet care assistant",
            font_size="17sp",
            color=MUTED_TEXT,
            size_hint_y=None,
            height=40
        ))

        cards = GridLayout(
            cols=2,
            spacing=15
        )

        self.pet_count = Label(
            text="0",
            font_size="36sp",
            bold=True,
            color=DARK_BROWN
        )

        cards.add_widget(
            self.create_card("Registered Pets", self.pet_count)
        )

        self.appointment_count = Label(
            text="0", font_size="36sp",
            bold=True, color=DARK_BROWN
        )

        self.vaccination_count = Label(
            text="0", font_size="36sp",
            bold=True, color=DARK_BROWN
        )

        self.reminder_count = Label(
            text="0", font_size="36sp",
            bold=True, color=DARK_BROWN
        )

        cards.add_widget(
            self.create_card(
                "Upcoming Appointments", self.appointment_count
            )
        )

        cards.add_widget(
            self.create_card(
                "Vaccination Records", self.vaccination_count
            )
        )

        cards.add_widget(
            self.create_card(
                "Upcoming Reminders", self.reminder_count
            )
        )

        layout.add_widget(cards)

        banner = ColoredBox(
            bg_color=BEIGE,
            rounded=True,
            orientation="vertical",
            padding=12,
            size_hint_y=None,
            height=100
        )

        banner.add_widget(Label(
            text="AI Pet Care Assistant",
            font_size="20sp",
            bold=True,
            color=TEXT_COLOR
        ))

        banner.add_widget(Label(
            text="Personalized care for your furry friends",
            font_size="15sp",
            color=MUTED_TEXT
        ))

        layout.add_widget(banner)
        self.add_widget(layout)

    def create_card(self, title, value):
        card = ColoredBox(
            bg_color=WHITE,
            rounded=True,
            orientation="vertical",
            padding=15
        )

        card.add_widget(Label(
            text=title,
            font_size="17sp",
            color=TEXT_COLOR
        ))

        card.add_widget(value)

        return card

    def on_pre_enter(self, *args):
        self.pet_count.text = str(
            len(self.service.list_pets())
        )

        now = datetime.now().isoformat(sep=" ", timespec="seconds")

        with closing(get_connection()) as conn:
            appointments = conn.execute(
                """
                SELECT COUNT(*) FROM Appointments
                WHERE datetime(appointment_date || ' ' ||
                    appointment_time) >= datetime(?)
                """,
                (now,)
            ).fetchone()[0]

            vaccinations = conn.execute(
                "SELECT COUNT(*) FROM Vaccinations"
            ).fetchone()[0]

            reminders = conn.execute(
                """
                SELECT COUNT(*) FROM Reminders
                WHERE datetime(reminder_datetime) >= datetime(?)
                """,
                (now,)
            ).fetchone()[0]

        self.appointment_count.text = str(appointments)
        self.vaccination_count.text = str(vaccinations)
        self.reminder_count.text = str(reminders)
