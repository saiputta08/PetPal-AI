from datetime import date

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

from models.health_record import HEALTH_CATEGORIES
from screens.base_pet_screen import BasePetRecordScreen
from services.health_record_service import HealthRecordService
from utils.theme import (
    DARK_BROWN,
    ERROR,
    MUTED_TEXT,
    TEXT_COLOR,
    WARM_BROWN,
    WHITE,
)
from utils.widgets import BrownButton, ColoredBox


class HealthScreen(BasePetRecordScreen):
    """Manage a pet's health records and vet visit notes."""

    screen_title = "Health Records"
    screen_subtitle = (
        "Log vet visits, vaccinations, medications, and follow-up notes"
    )

    def __init__(self, **kwargs):
        self.service = HealthRecordService()
        super().__init__(**kwargs)

    def build_action_bar(self, action_bar):
        add_button = BrownButton(text="+ Add Record")
        add_button.bind(on_release=lambda *_: self.open_form())

        summary_button = BrownButton(
            text="AI Health Summary",
            background_color=DARK_BROWN,
        )
        summary_button.bind(on_release=lambda *_: self.show_health_summary())

        vet_button = BrownButton(
            text="AI Vet Questions",
            background_color=DARK_BROWN,
        )
        vet_button.bind(on_release=lambda *_: self.show_vet_questions())

        action_bar.add_widget(add_button)
        action_bar.add_widget(summary_button)
        action_bar.add_widget(vet_button)

    def refresh_records(self):
        """Display health records for the selected pet, most recent first."""

        self.record_list.clear_widgets()

        if self.selected_pet_id is None:
            self.show_empty("Please select or register a pet first.")
            return

        records = self.service.list_records(self.selected_pet_id)

        if not records:
            self.show_empty(
                "No health records yet for this pet. "
                "Add the first record to save vet visits and notes!",
                cta_text="+ Add First Health Record",
                cta_callback=self.open_form,
            )
            return

        for record in records:
            self.record_list.add_widget(self.create_card(record))

    def create_card(self, record):
        """Create a card for a health record with View, Edit, and Delete."""

        card = ColoredBox(
            bg_color=WHITE,
            rounded=True,
            orientation="vertical",
            padding=14,
            spacing=6,
            size_hint_y=None,
            height=190,
        )

        card.add_widget(Label(
            text=f"{record.category}  •  {record.record_date}",
            bold=True,
            color=DARK_BROWN,
        ))

        card.add_widget(Label(
            text=record.title,
            bold=True,
            font_size="20sp",
            color=TEXT_COLOR,
        ))

        card.add_widget(Label(
            text=f"Notes: {record.preview_notes()}",
            color=MUTED_TEXT,
            shorten=True,
            shorten_from="right",
        ))

        buttons = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=40,
        )

        view_button = BrownButton(
            text="View Details",
            background_color=DARK_BROWN,
        )
        view_button.bind(on_release=lambda *_: self.open_details(record))

        edit_button = BrownButton(text="Edit")
        edit_button.bind(on_release=lambda *_: self.open_form(record))

        delete_button = BrownButton(
            text="Delete",
            background_color=ERROR,
        )
        delete_button.bind(
            on_release=lambda *_: self.confirm_delete(record)
        )

        buttons.add_widget(view_button)
        buttons.add_widget(edit_button)
        buttons.add_widget(delete_button)
        card.add_widget(buttons)

        return card

    def confirm_delete(self, record):
        """Confirm deletion of a health record."""

        self.confirm_delete_dialog(
            f"{record.category} — {record.title}",
            lambda: self.service.remove_record(record.record_id),
        )

    def open_details(self, record):
        """Open a full-detail view for reading saved notes."""

        body = (
            f"Category: {record.category}\n"
            f"Date: {record.record_date}\n"
            f"Title: {record.title}\n\n"
            f"Notes:\n{record.notes or 'No notes saved for this record.'}"
        )

        self.show_text_popup(
            "Health Record Details",
            body,
            extra_buttons=[
                ("Edit", WARM_BROWN, lambda: self.open_form(record)),
                ("Delete", ERROR, lambda: self.confirm_delete(record)),
            ],
        )

    def open_form(self, record=None):
        """Open the add or edit health record form."""

        if self.selected_pet_id is None:
            self.show_message("Please select a pet first.")
            return

        pet_id = self.selected_pet_id

        form = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=8,
        )

        scroll = ScrollView()
        input_layout = GridLayout(
            cols=1,
            spacing=8,
            size_hint_y=None,
        )
        input_layout.bind(
            minimum_height=input_layout.setter("height")
        )

        input_layout.add_widget(Label(
            text="Category *",
            size_hint_y=None,
            height=24,
        ))

        category_spinner = Spinner(
            text=record.category if record else HEALTH_CATEGORIES[0],
            values=HEALTH_CATEGORIES,
            background_normal="",
            background_color=WARM_BROWN,
            color=WHITE,
            size_hint_y=None,
            height=42,
        )
        input_layout.add_widget(category_spinner)

        input_layout.add_widget(Label(
            text="Date * (YYYY-MM-DD)",
            size_hint_y=None,
            height=24,
        ))

        date_input = TextInput(
            text=record.record_date if record else date.today().isoformat(),
            hint_text="YYYY-MM-DD",
            multiline=False,
            size_hint_y=None,
            height=40,
        )
        input_layout.add_widget(date_input)

        input_layout.add_widget(Label(
            text="Title *",
            size_hint_y=None,
            height=24,
        ))

        title_input = TextInput(
            text=record.title if record else "",
            hint_text="e.g., Annual checkup",
            multiline=False,
            size_hint_y=None,
            height=40,
        )
        input_layout.add_widget(title_input)

        input_layout.add_widget(Label(
            text="Notes (follow-up details, observations)",
            size_hint_y=None,
            height=24,
        ))

        notes_input = TextInput(
            text=(record.notes or "") if record else "",
            hint_text="Write down what happened or what the vet asked to follow up on...",
            multiline=True,
            size_hint_y=None,
            height=120,
        )
        input_layout.add_widget(notes_input)

        scroll.add_widget(input_layout)
        form.add_widget(scroll)

        error_label = Label(
            text="",
            color=ERROR,
            size_hint_y=None,
            height=34,
        )
        form.add_widget(error_label)

        popup = Popup(
            title="Edit Health Record" if record else "Add Health Record",
            content=form,
            size_hint=(0.85, 0.92),
            auto_dismiss=False,
        )

        def save_entry(*_):
            data = {
                "category": category_spinner.text,
                "record_date": date_input.text.strip(),
                "title": title_input.text.strip(),
                "notes": notes_input.text.strip(),
            }

            try:
                if record:
                    self.service.edit_record(record.record_id, **data)
                else:
                    self.service.register_record(pet_id=pet_id, **data)

                popup.dismiss()
                self.refresh_records()
            except ValueError as error:
                error_label.text = str(error)

        buttons = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=45,
        )

        save_button = BrownButton(text="Save")
        save_button.bind(on_release=save_entry)

        cancel_button = BrownButton(text="Cancel")
        cancel_button.bind(on_release=lambda *_: popup.dismiss())

        buttons.add_widget(save_button)
        buttons.add_widget(cancel_button)
        form.add_widget(buttons)

        popup.open()

    def show_health_summary(self):
        """Display an AI summary of recent health records."""

        if self.selected_pet_id is None:
            self.show_message("Please select a pet first.")
            return

        summary = self.ai_service.health_summary(self.selected_pet_id)
        self.show_text_popup("AI Health Summary", summary)

    def show_vet_questions(self):
        """Display AI-generated vet visit questions based on saved notes."""

        if self.selected_pet_id is None:
            self.show_message("Please select a pet first.")
            return

        questions = self.ai_service.vet_questions(self.selected_pet_id)
        self.show_text_popup("AI Questions for the Vet", questions)
