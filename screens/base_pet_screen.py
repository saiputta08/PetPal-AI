from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.screenmanager import Screen

from services.ai_service import AIService
from services.pet_service import PetService
from utils.theme import (
    BACKGROUND,
    BEIGE,
    DARK_BROWN,
    ERROR,
    MUTED_TEXT,
    TEXT_COLOR,
    WARM_BROWN,
    WHITE,
)
from utils.widgets import BrownButton, ColoredBox


class BasePetRecordScreen(Screen):
    """Shared base screen for pet-scoped care and health screens."""

    screen_title = ""
    screen_subtitle = ""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.pet_service = PetService()
        self.ai_service = AIService()
        self.pets = {}
        self.pet_labels_by_id = {}
        self.selected_pet_id = None

        layout = ColoredBox(
            bg_color=BACKGROUND,
            orientation="vertical",
            padding=20,
            spacing=14,
        )

        layout.add_widget(Label(
            text=self.screen_title,
            font_size="30sp",
            bold=True,
            color=TEXT_COLOR,
            size_hint_y=None,
            height=50,
        ))

        layout.add_widget(Label(
            text=self.screen_subtitle,
            color=MUTED_TEXT,
            size_hint_y=None,
            height=30,
        ))

        self.pet_spinner = Spinner(
            text="Select a pet",
            values=[],
            background_normal="",
            background_color=WARM_BROWN,
            color=WHITE,
            size_hint_y=None,
            height=45,
        )
        self.pet_spinner.bind(text=self.select_pet)
        layout.add_widget(self.pet_spinner)

        self.action_bar = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=46,
        )
        self.build_action_bar(self.action_bar)
        layout.add_widget(self.action_bar)

        scroll = ScrollView()

        self.record_list = GridLayout(
            cols=1,
            spacing=12,
            size_hint_y=None,
        )
        self.record_list.bind(
            minimum_height=self.record_list.setter("height")
        )

        scroll.add_widget(self.record_list)
        layout.add_widget(scroll)

        self.add_widget(layout)

    def build_action_bar(self, action_bar):
        """Populate screen-specific action buttons."""
        raise NotImplementedError

    def refresh_records(self):
        """Refresh the record list for the currently selected pet."""
        raise NotImplementedError

    def on_pre_enter(self, *args):
        """Refresh available pets and sync selection when opening screen."""

        pets = self.pet_service.list_pets()
        self.pets = {
            f"{pet.name} (ID: {pet.pet_id})": pet.pet_id
            for pet in pets
        }
        self.pet_labels_by_id = {
            pet_id: label
            for label, pet_id in self.pets.items()
        }

        self.pet_spinner.values = list(self.pets.keys())

        app = App.get_running_app()
        app_pet_id = getattr(app, "selected_pet_id", None) if app else None

        target_label = None
        if app_pet_id in self.pet_labels_by_id:
            target_label = self.pet_labels_by_id[app_pet_id]
        elif self.pet_spinner.text in self.pets:
            target_label = self.pet_spinner.text
        elif self.pets:
            target_label = next(iter(self.pets))

        previous_text = self.pet_spinner.text
        new_text = target_label or "Select a pet"
        self.pet_spinner.text = new_text
        if new_text == previous_text:
            self.select_pet(self.pet_spinner, new_text)

    def select_pet(self, instance, value):
        """Switch active pet and reload records."""

        self.selected_pet_id = self.pets.get(value)

        app = App.get_running_app()
        if app is not None:
            app.selected_pet_id = self.selected_pet_id

        self.refresh_records()

    def show_empty(self, message, cta_text=None, cta_callback=None):
        """Display an empty-state panel with an optional primary CTA."""

        box = ColoredBox(
            bg_color=BEIGE,
            rounded=True,
            orientation="vertical",
            padding=20,
            spacing=12,
            size_hint_y=None,
            height=150 if cta_text else 95,
        )

        msg_label = Label(
            text=message,
            color=TEXT_COLOR,
            halign="center",
            valign="middle",
        )
        msg_label.bind(
            width=lambda widget, width: setattr(
                widget, "text_size", (width - 20, None)
            )
        )
        box.add_widget(msg_label)

        if cta_text and cta_callback:
            cta_btn = BrownButton(
                text=cta_text,
                size_hint_y=None,
                height=44,
            )
            cta_btn.bind(on_release=lambda *_: cta_callback())
            box.add_widget(cta_btn)

        self.record_list.add_widget(box)

    def show_text_popup(self, title, body_text, extra_buttons=None):
        """Show scrollable read-only text in a modal popup."""

        container = ColoredBox(
            bg_color=BACKGROUND,
            orientation="vertical",
            padding=16,
            spacing=12,
        )

        scroll = ScrollView()
        text_label = Label(
            text=body_text,
            color=TEXT_COLOR,
            font_size="15sp",
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        text_label.bind(
            width=lambda widget, width: setattr(
                widget, "text_size", (width - 10, None)
            )
        )
        text_label.bind(
            texture_size=lambda widget, size: setattr(
                widget, "height", max(size[1], 40)
            )
        )
        scroll.add_widget(text_label)
        container.add_widget(scroll)

        button_row = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=44,
        )

        popup = Popup(
            title=title,
            content=container,
            size_hint=(0.82, 0.72),
            auto_dismiss=True,
        )

        if extra_buttons:
            for btn_text, btn_color, callback in extra_buttons:
                btn = BrownButton(
                    text=btn_text,
                    background_color=btn_color or DARK_BROWN,
                )
                btn.bind(
                    on_release=lambda *_, cb=callback: (
                        popup.dismiss(),
                        cb(),
                    )
                )
                button_row.add_widget(btn)

        close_btn = BrownButton(text="Close")
        close_btn.bind(on_release=lambda *_: popup.dismiss())
        button_row.add_widget(close_btn)

        container.add_widget(button_row)
        popup.open()

    def confirm_delete_dialog(self, item_label, on_confirm):
        """Prompt for confirmation before deleting an entry."""

        layout = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10,
        )

        prompt = Label(
            text=f"Delete {item_label}?",
            halign="center",
            valign="middle",
        )
        prompt.bind(
            width=lambda widget, width: setattr(
                widget, "text_size", (width - 10, None)
            )
        )
        layout.add_widget(prompt)

        popup = Popup(
            title="Confirm Delete",
            content=layout,
            size_hint=(0.62, 0.4),
            auto_dismiss=False,
        )

        def handle_delete(*_):
            try:
                on_confirm()
                popup.dismiss()
                self.refresh_records()
            except ValueError as error:
                popup.dismiss()
                self.show_message(str(error))

        buttons = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=44,
        )

        delete_btn = BrownButton(
            text="Yes, Delete",
            background_color=ERROR,
        )
        delete_btn.bind(on_release=handle_delete)

        cancel_btn = BrownButton(text="Cancel")
        cancel_btn.bind(on_release=lambda *_: popup.dismiss())

        buttons.add_widget(delete_btn)
        buttons.add_widget(cancel_btn)
        layout.add_widget(buttons)

        popup.open()

    def show_message(self, message):
        """Display a brief notification dialog."""

        self.show_text_popup("PetPal AI", str(message))
