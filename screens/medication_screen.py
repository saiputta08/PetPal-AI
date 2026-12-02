from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup

from services.pet_service import PetService
from services.medication_service import MedicationService
from utils.widgets import ColoredBox, BrownButton
from utils.theme import (
    BACKGROUND, WHITE, TEXT_COLOR,
    MUTED_TEXT, ERROR, SUCCESS
)


class MedicationScreen(Screen):
    """Manage pet medication records."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.service = MedicationService()
        self.pet_service = PetService()
        self.pets = {}
        self.selected_pet_id = None

        layout = ColoredBox(
            bg_color=BACKGROUND,
            orientation="vertical",
            padding=20,
            spacing=15
        )

        # Screen title
        layout.add_widget(Label(
            text="Medications",
            font_size="30sp",
            bold=True,
            color=TEXT_COLOR,
            size_hint_y=None,
            height=55
        ))

        layout.add_widget(Label(
            text="Manage your pet's medication schedule",
            color=MUTED_TEXT,
            size_hint_y=None,
            height=35
        ))

        # Pet selection
        self.pet_spinner = Spinner(
            text="Select a pet",
            values=[],
            size_hint_y=None,
            height=45
        )

        self.pet_spinner.bind(text=self.select_pet)
        layout.add_widget(self.pet_spinner)

        # Add medication button
        add_button = BrownButton(
            text="+ Add Medication",
            size_hint_y=None,
            height=48
        )

        add_button.bind(
            on_release=lambda *_: self.open_form()
        )

        layout.add_widget(add_button)

        # Scrollable medication list
        scroll = ScrollView()

        self.record_list = GridLayout(
            cols=1,
            spacing=12,
            size_hint_y=None
        )

        self.record_list.bind(
            minimum_height=self.record_list.setter("height")
        )

        scroll.add_widget(self.record_list)
        layout.add_widget(scroll)

        self.add_widget(layout)

    def on_pre_enter(self, *args):
        """Refresh pets when opening the screen."""

        pets = self.pet_service.list_pets()

        self.pets = {
            f"{pet.name} (ID: {pet.pet_id})": pet.pet_id
            for pet in pets
        }

        self.pet_spinner.values = list(self.pets.keys())

        if self.pet_spinner.text not in self.pets:
            self.pet_spinner.text = "Select a pet"

        self.select_pet(
            self.pet_spinner,
            self.pet_spinner.text
        )

    def select_pet(self, instance, value):
        """Select a pet and display its medications."""

        self.selected_pet_id = self.pets.get(value)
        self.refresh_records()

    def refresh_records(self):
        """Display medications for the selected pet."""

        self.record_list.clear_widgets()

        if self.selected_pet_id is None:
            self.show_empty("Please select a pet.")
            return

        records = self.service.list_medications(
            self.selected_pet_id
        )

        if not records:
            self.show_empty(
                "No medications yet. Click Add Medication!"
            )
            return

        for record in records:
            self.record_list.add_widget(
                self.create_card(record)
            )

    def show_empty(self, message):

        self.record_list.add_widget(Label(
            text=message,
            color=MUTED_TEXT,
            size_hint_y=None,
            height=80
        ))

    def create_card(self, record):
        """Create a medication record card."""

        card = ColoredBox(
            bg_color=WHITE,
            rounded=True,
            orientation="vertical",
            padding=12,
            spacing=5,
            size_hint_y=None,
            height=300
        )

        card.add_widget(Label(
            text=record.medication_name,
            bold=True,
            font_size="22sp",
            color=TEXT_COLOR
        ))

        details = [
            f"Dosage: {record.dosage}",
            f"Frequency: {record.frequency}",
            f"Start date: {record.start_date}",
            f"End date: {record.end_date or 'Not specified'}"
        ]

        for detail in details:
            card.add_widget(Label(
                text=detail,
                color=TEXT_COLOR
            ))

        status = record.get_status()

        card.add_widget(Label(
            text=f"Status: {status}",
            color=SUCCESS if status == "Active"
            else MUTED_TEXT
        ))

        card.add_widget(Label(
            text=f"Notes: {record.notes or 'None'}",
            color=MUTED_TEXT,
            shorten=True,
            shorten_from="right"
        ))

        buttons = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=40
        )

        edit_button = BrownButton(text="Edit")

        edit_button.bind(
            on_release=lambda *_: self.open_form(record)
        )

        delete_button = BrownButton(
            text="Delete",
            background_color=ERROR
        )

        delete_button.bind(
            on_release=lambda *_: self.confirm_delete(record)
        )

        buttons.add_widget(edit_button)
        buttons.add_widget(delete_button)
        card.add_widget(buttons)

        return card

    def open_form(self, record=None):
        """Open the add or edit medication form."""

        if self.selected_pet_id is None:
            self.show_message("Please select a pet first.")
            return

        pet_id = self.selected_pet_id

        form = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=8
        )

        # Scrollable input fields
        scroll = ScrollView()

        input_layout = GridLayout(
            cols=1,
            spacing=8,
            size_hint_y=None
        )

        input_layout.bind(
            minimum_height=input_layout.setter("height")
        )

        fields = {}

        field_names = {
            "medication_name": "Medication name",
            "dosage": "Dosage",
            "frequency": "Frequency",
            "start_date": "Start date (YYYY-MM-DD)",
            "end_date": "End date (YYYY-MM-DD)",
            "notes": "Notes"
        }

        for field, title in field_names.items():

            input_layout.add_widget(Label(
                text=title,
                size_hint_y=None,
                height=25
            ))

            value = ""

            if record:
                value = getattr(record, field) or ""

            fields[field] = TextInput(
                text=value,
                multiline=False,
                size_hint_y=None,
                height=40
            )

            input_layout.add_widget(fields[field])

        scroll.add_widget(input_layout)
        form.add_widget(scroll)

        popup = Popup(
            title="Edit Medication" if record
            else "Add Medication",
            content=form,
            size_hint=(0.85, 0.95),
            auto_dismiss=False
        )

        error_label = Label(
            text="",
            color=ERROR,
            size_hint_y=None,
            height=35
        )

        form.add_widget(error_label)

        def save_record(*args):

            data = {
                field: widget.text.strip()
                for field, widget in fields.items()
            }

            try:
                if record:
                    self.service.edit_medication(
                        record.medication_id,
                        **data
                    )
                else:
                    self.service.register_medication(
                        pet_id=pet_id,
                        **data
                    )

                popup.dismiss()
                self.refresh_records()

            except ValueError as error:
                error_label.text = str(error)

        buttons = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=45
        )

        save_button = BrownButton(text="Save")
        save_button.bind(on_release=save_record)

        cancel_button = BrownButton(text="Cancel")

        cancel_button.bind(
            on_release=lambda *_: popup.dismiss()
        )

        buttons.add_widget(save_button)
        buttons.add_widget(cancel_button)

        form.add_widget(buttons)
        popup.open()

    def confirm_delete(self, record):
        """Ask for confirmation before deleting."""

        layout = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        layout.add_widget(Label(
            text=f"Delete {record.medication_name}?"
        ))

        popup = Popup(
            title="Confirm Delete",
            content=layout,
            size_hint=(0.6, 0.4),
            auto_dismiss=False
        )

        def delete_record(*args):

            try:
                self.service.remove_medication(
                    record.medication_id
                )

                popup.dismiss()
                self.refresh_records()

            except ValueError as error:
                popup.dismiss()
                self.show_message(str(error))

        delete_button = BrownButton(
            text="Yes, Delete",
            background_color=ERROR
        )

        delete_button.bind(on_release=delete_record)

        cancel_button = BrownButton(text="Cancel")

        cancel_button.bind(
            on_release=lambda *_: popup.dismiss()
        )

        layout.add_widget(delete_button)
        layout.add_widget(cancel_button)

        popup.open()

    def show_message(self, message):
        """Display a message to the user."""

        Popup(
            title="PetPal AI",
            content=Label(text=message),
            size_hint=(0.7, 0.35)
        ).open()