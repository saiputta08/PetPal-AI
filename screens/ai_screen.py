from kivy.clock import Clock
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from services.ai_service import AIService
from utils.widgets import ColoredBox, BrownButton
from utils.theme import (
    WHITE, BACKGROUND, BEIGE, TEXT_COLOR,
    MUTED_TEXT, WARM_BROWN, DARK_BROWN
)


class AIScreen(Screen):
    """PetPal AI conversation interface."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.service = AIService()
        self.pet_options = {}

        layout = ColoredBox(
            bg_color=BACKGROUND,
            orientation="vertical",
            padding=20,
            spacing=12
        )

        layout.add_widget(Label(
            text="AI Pet Care Assistant",
            font_size="28sp",
            bold=True,
            color=TEXT_COLOR,
            size_hint_y=None,
            height=45
        ))

        layout.add_widget(Label(
            text="Personalized guidance for your furry friends",
            color=MUTED_TEXT,
            size_hint_y=None,
            height=30
        ))

        controls = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=45
        )

        controls.add_widget(Label(
            text="Select Pet:",
            color=TEXT_COLOR,
            size_hint_x=None,
            width=100
        ))

        self.pet_selector = Spinner(
            text="General Question",
            values=("General Question",),
            background_normal="",
            background_color=WARM_BROWN
        )

        controls.add_widget(self.pet_selector)

        clear = BrownButton(
            text="Clear Chat",
            size_hint_x=None,
            width=120
        )

        clear.bind(
            on_release=lambda *_: self.clear_chat()
        )

        controls.add_widget(clear)
        layout.add_widget(controls)

        self.scroll = ScrollView()

        self.messages = GridLayout(
            cols=1,
            spacing=12,
            padding=10,
            size_hint_y=None
        )

        self.messages.bind(
            minimum_height=self.messages.setter("height")
        )

        self.scroll.add_widget(self.messages)
        layout.add_widget(self.scroll)

        input_row = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=50
        )

        self.question = TextInput(
            hint_text="Ask a question about your pet...",
            multiline=False,
            font_size="16sp"
        )

        self.question.bind(
            on_text_validate=self.send_question
        )

        send = BrownButton(
            text="Send",
            size_hint_x=None,
            width=100
        )

        send.bind(on_release=self.send_question)

        input_row.add_widget(self.question)
        input_row.add_widget(send)

        layout.add_widget(input_row)

        layout.add_widget(Label(
            text="Preview mode - AI model not connected",
            color=MUTED_TEXT,
            font_size="12sp",
            size_hint_y=None,
            height=22
        ))

        layout.add_widget(Label(
            text="Not a substitute for professional veterinary care.",
            color=MUTED_TEXT,
            font_size="12sp",
            size_hint_y=None,
            height=22
        ))

        self.add_widget(layout)
        self.clear_chat()

    def on_pre_enter(self, *args):
        """Refresh the registered pet selection."""

        self.pet_options = {"General Question": None}

        for pet in self.service.get_available_pets():
            option = (
                f"{pet.name} - {pet.breed} "
                f"(ID: {pet.pet_id})"
            )

            self.pet_options[option] = pet.pet_id

        self.pet_selector.values = tuple(
            self.pet_options.keys()
        )

        if self.pet_selector.text not in self.pet_options:
            self.pet_selector.text = "General Question"

    def add_message(self, sender, message):
        """Display a conversation message."""

        is_user = sender == "You"

        bubble = ColoredBox(
            bg_color=WARM_BROWN if is_user else BEIGE,
            rounded=True,
            orientation="vertical",
            padding=12,
            size_hint_y=None
        )

        label = Label(
            text=f"{sender}\n\n{message}",
            color=WHITE if is_user else TEXT_COLOR,
            font_size="15sp",
            halign="left",
            valign="middle",
            size_hint_y=None
        )

        label.bind(
            width=lambda widget, width:
            setattr(widget, "text_size", (width, None))
        )

        def resize_message(widget, size):
            widget.height = size[1]
            bubble.height = size[1] + 24

        label.bind(texture_size=resize_message)

        bubble.add_widget(label)
        self.messages.add_widget(bubble)

        Clock.schedule_once(
            lambda dt: setattr(self.scroll, "scroll_y", 0),
            0
        )

    def send_question(self, *args):
        """Send a question to the AI service."""

        question = self.question.text.strip()

        if not question:
            return

        pet_id = self.pet_options.get(
            self.pet_selector.text
        )

        self.add_message("You", question)
        self.question.text = ""

        try:
            response = self.service.ask(
                question,
                pet_id
            )

        except ValueError as error:
            response = str(error)

        self.add_message(
            "PetPal Assistant",
            response
        )

    def clear_chat(self):
        """Clear the current conversation."""

        self.messages.clear_widgets()

        self.add_message(
            "PetPal Assistant",
            "Hello! Select a pet or ask a general pet care question. "
            "The AI model is not connected yet."
        )
