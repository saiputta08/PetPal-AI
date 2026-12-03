from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup

from services.pet_service import PetService
from services.appointment_service import AppointmentService
from utils.widgets import ColoredBox, BrownButton
from utils.theme import BACKGROUND, WHITE, TEXT_COLOR, MUTED_TEXT, ERROR


class AppointmentScreen(Screen):
    """Add, view, edit and delete vet appointments."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = AppointmentService()
        self.pet_service = PetService()
        self.pets = {}
        self.selected_pet_id = None

        layout = ColoredBox(bg_color=BACKGROUND, orientation="vertical",
                            padding=18, spacing=10)
        layout.add_widget(Label(text="Vet Appointments", font_size="28sp",
                                bold=True, color=TEXT_COLOR,
                                size_hint_y=None, height=48))
        layout.add_widget(Label(text="Schedule and manage your pet's vet visits",
                                color=MUTED_TEXT, size_hint_y=None, height=28))
        self.pet_spinner = Spinner(text="Select a pet", values=[],
                                   size_hint_y=None, height=44)
        self.pet_spinner.bind(text=self.select_pet)
        layout.add_widget(self.pet_spinner)
        add = BrownButton(text="+ Add Appointment", size_hint_y=None, height=46)
        add.bind(on_release=lambda *_: self.open_form())
        layout.add_widget(add)

        scroll = ScrollView()
        self.record_list = GridLayout(cols=1, spacing=10, size_hint_y=None)
        self.record_list.bind(minimum_height=self.record_list.setter("height"))
        scroll.add_widget(self.record_list)
        layout.add_widget(scroll)
        self.add_widget(layout)

    def on_pre_enter(self, *args):
        pets = self.pet_service.list_pets()
        self.pets = {f"{p.name} (ID: {p.pet_id})": p.pet_id for p in pets}
        self.pet_spinner.values = list(self.pets)
        if self.pet_spinner.text not in self.pets:
            self.pet_spinner.text = "Select a pet"
        self.select_pet(self.pet_spinner, self.pet_spinner.text)

    def select_pet(self, _instance, value):
        self.selected_pet_id = self.pets.get(value)
        self.refresh_records()

    def refresh_records(self):
        self.record_list.clear_widgets()
        if self.selected_pet_id is None:
            self.show_empty("Please select a pet.")
            return
        records = self.service.list_for_pet(self.selected_pet_id)
        if not records:
            self.show_empty("No appointments yet. Select Add Appointment.")
            return
        for item in records:
            card = ColoredBox(bg_color=WHITE, rounded=True, orientation="vertical",
                              padding=12, spacing=5, size_hint_y=None, height=190)
            card.add_widget(Label(text=f"{item.appointment_date} at {item.appointment_time}",
                                  color=TEXT_COLOR, bold=True, font_size="18sp"))
            for line in (f"Clinic/Vet: {item.clinic_name}",
                         f"Reason: {item.reason}",
                         f"Notes: {item.notes or 'None'}"):
                card.add_widget(Label(text=line, color=MUTED_TEXT))
            actions = BoxLayout(size_hint_y=None, height=38, spacing=8)
            edit = BrownButton(text="Edit")
            delete = BrownButton(text="Delete", background_color=ERROR)
            edit.bind(on_release=lambda *_args, r=item: self.open_form(r))
            delete.bind(on_release=lambda *_args, r=item: self.confirm_delete(r))
            actions.add_widget(edit)
            actions.add_widget(delete)
            card.add_widget(actions)
            self.record_list.add_widget(card)

    def show_empty(self, message):
        self.record_list.add_widget(Label(text=message, color=MUTED_TEXT,
                                          size_hint_y=None, height=70))

    def open_form(self, record=None):
        if self.selected_pet_id is None:
            self.message("Please select a pet first.")
            return
        form = BoxLayout(orientation="vertical", padding=12, spacing=6)
        scroll = ScrollView()
        fields_layout = GridLayout(cols=1, spacing=5, size_hint_y=None)
        fields_layout.bind(minimum_height=fields_layout.setter("height"))
        fields = {}
        specs = {
            "appointment_date": "Appointment date (YYYY-MM-DD)",
            "appointment_time": "Appointment time (HH:MM, 24-hour)",
            "clinic_name": "Clinic or vet name",
            "reason": "Reason for visit",
            "notes": "Optional notes"
        }
        for key, title in specs.items():
            fields_layout.add_widget(Label(text=title, size_hint_y=None, height=24,
                                           color=TEXT_COLOR))
            fields[key] = TextInput(text=(getattr(record, key) or "") if record else "",
                                    multiline=(key == "notes"), size_hint_y=None,
                                    height=65 if key == "notes" else 40)
            fields_layout.add_widget(fields[key])
        scroll.add_widget(fields_layout)
        form.add_widget(scroll)
        error = Label(text="", color=ERROR, size_hint_y=None, height=32)
        form.add_widget(error)
        actions = BoxLayout(size_hint_y=None, height=42, spacing=8)
        save, cancel = BrownButton(text="Save"), BrownButton(text="Cancel")
        actions.add_widget(save)
        actions.add_widget(cancel)
        form.add_widget(actions)
        popup = Popup(title="Edit Appointment" if record else "Add Appointment",
                      content=form, size_hint=(0.86, 0.9), auto_dismiss=False)

        def save_record(*_):
            data = {key: widget.text.strip() for key, widget in fields.items()}
            try:
                if record:
                    self.service.edit(record.appointment_id, **data)
                else:
                    self.service.add(pet_id=self.selected_pet_id, **data)
                popup.dismiss()
                self.refresh_records()
            except (ValueError, TypeError) as exc:
                error.text = str(exc)
        save.bind(on_release=save_record)
        cancel.bind(on_release=popup.dismiss)
        popup.open()

    def confirm_delete(self, record):
        self.confirm(f"Delete the appointment at {record.clinic_name}?",
                     lambda: self._delete(record.appointment_id))

    def _delete(self, appointment_id):
        try:
            self.service.remove(appointment_id)
            self.refresh_records()
        except ValueError as exc:
            self.message(str(exc))

    def confirm(self, message, action):
        content = BoxLayout(orientation="vertical", padding=12, spacing=10)
        content.add_widget(Label(text=message))
        buttons = BoxLayout(size_hint_y=None, height=42, spacing=8)
        popup = Popup(title="Please confirm", content=content,
                      size_hint=(0.7, 0.35))
        yes, no = BrownButton(text="Delete"), BrownButton(text="Cancel")
        yes.bind(on_release=lambda *_: (popup.dismiss(), action()))
        no.bind(on_release=popup.dismiss)
        buttons.add_widget(yes)
        buttons.add_widget(no)
        content.add_widget(buttons)
        popup.open()

    def message(self, message):
        Popup(title="PetPal AI", content=Label(text=str(message)),
              size_hint=(0.7, 0.35)).open()
