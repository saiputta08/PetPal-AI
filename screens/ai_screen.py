import os
from threading import Thread
from kivy.app import App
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
        self.is_processing = False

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

        self.clear_button = BrownButton(
            text="Clear Chat",
            size_hint_x=None,
            width=120
        )

        self.clear_button.bind(
            on_release=lambda *_: self.clear_chat()
        )

        controls.add_widget(self.clear_button)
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

        quick_row = BoxLayout(
            spacing=8,
            size_hint_y=None,
            height=40
        )

        for label_text, prompt_text in (
            ("Feeding Summary", "Feeding summary"),
            ("Health Summary", "Health summary"),
            ("Vet Questions", "Vet questions"),
        ):
            quick_btn = BrownButton(
                text=label_text,
                background_color=DARK_BROWN,
                font_size="14sp"
            )
            quick_btn.bind(
                on_release=lambda *_, p=prompt_text: self.run_quick_prompt(p)
            )
            quick_row.add_widget(quick_btn)

        layout.add_widget(quick_row)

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

        self.send_button = BrownButton(
            text="Send",
            size_hint_x=None,
            width=100
        )

        self.send_button.bind(on_release=self.send_question)

        input_row.add_widget(self.question)
        input_row.add_widget(self.send_button)

        layout.add_widget(input_row)

        self.status_label = Label(
            text="Gemini API key configured" if os.getenv("GEMINI_API_KEY")
                 else "Gemini API key not configured",
            color=MUTED_TEXT,
            font_size="12sp",
            size_hint_y=None,
            height=22
        )

        layout.add_widget(self.status_label)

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

        app = App.get_running_app()
        app_pet_id = getattr(app, "selected_pet_id", None) if app else None

        matched = next(
            (opt for opt, pid in self.pet_options.items() if pid == app_pet_id),
            None
        )
        if app_pet_id is not None and matched:
            self.pet_selector.text = matched
        elif self.pet_selector.text not in self.pet_options:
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

    def run_quick_prompt(self, prompt_text):
        """Send a predefined prompt to the AI service."""

        self.question.text = prompt_text
        self.send_question()

    def send_question(self, *args):
        """Send a question without blocking the interface."""

        if self.is_processing:
            return

        question = self.question.text.strip()

        if not question:
            return

        pet_id = self.pet_options.get(
            self.pet_selector.text
        )

        self.add_message("You", question)
        self.question.text = ""

        self.is_processing = True
        self.send_button.disabled = True
        self.clear_button.disabled = True
        self.pet_selector.disabled = True
        self.question.disabled = True

        self.status_label.text = "Generating response..."
        self.send_button.text = "Wait..."

        Thread(
            target=self.process_question,
            args=(question, pet_id),
            daemon=True
        ).start()

    def process_question(self, question, pet_id):
        """Execute the AI request on a background thread."""

        try:
            response = self.service.ask(question, pet_id)

        except ValueError as error:
            response = str(error)

        except Exception:
            response = "Unable to process your question. Please try again."

        Clock.schedule_once(
            lambda dt: self.finish_response(response),
            0
        )

    def finish_response(self, response):
        """Update the interface on the main Kivy thread."""

        self.add_message("PetPal Assistant", response)

        self.is_processing = False
        self.send_button.disabled = False
        self.clear_button.disabled = False
        self.pet_selector.disabled = False
        self.question.disabled = False

        self.send_button.text = "Send"
        self.status_label.text = (
            "Gemini API key configured" if os.getenv("GEMINI_API_KEY")
            else "Gemini API key not configured"
        )

    def clear_chat(self):
        """Clear the current conversation."""

        self.messages.clear_widgets()

        self.add_message(
            "PetPal Assistant",
            "Hello! Select a pet or ask a general pet care question. "
            "For AI-generated answers, your question, selected pet profile and relevant saved vaccination, medication, appointment, reminder, feeding and health information are sent to Gemini. "
            "Please avoid sharing sensitive personal information."
        )
