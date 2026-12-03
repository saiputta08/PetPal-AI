from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup

from database.appointment_repository import get_all_appointments
from services.reminder_service import ReminderService
from utils.widgets import ColoredBox, BrownButton
from utils.theme import BACKGROUND, WHITE, TEXT_COLOR, MUTED_TEXT, ERROR


class ReminderScreen(Screen):
    """Create, view, edit and remove in-app appointment reminders."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = ReminderService()
        self.appointments = {}

        layout = ColoredBox(bg_color=BACKGROUND, orientation="vertical",
                            padding=18, spacing=10)
        layout.add_widget(Label(text="Appointment Reminders", font_size="28sp",
                                bold=True, color=TEXT_COLOR,
                                size_hint_y=None, height=48))
        layout.add_widget(Label(text="Reminders are saved inside this app",
                                color=MUTED_TEXT, size_hint_y=None, height=28))
        add = BrownButton(text="+ Add Reminder", size_hint_y=None, height=46)
        add.bind(on_release=lambda *_: self.open_form())
        layout.add_widget(add)
        scroll = ScrollView()
        self.record_list = GridLayout(cols=1, spacing=10, size_hint_y=None)
        self.record_list.bind(minimum_height=self.record_list.setter("height"))
        scroll.add_widget(self.record_list)
        layout.add_widget(scroll)
        self.add_widget(layout)

    def on_pre_enter(self, *args):
        self.refresh_records()

    def refresh_records(self):
        self.record_list.clear_widgets()
        records = self.service.list_all()
        if not records:
            self.record_list.add_widget(Label(
                text="No reminders yet. Add a reminder for a saved appointment.",
                color=MUTED_TEXT, size_hint_y=None, height=70))
            return
        for item in records:
            card = ColoredBox(bg_color=WHITE, rounded=True, orientation="vertical",
                              padding=12, spacing=5, size_hint_y=None, height=185)
            card.add_widget(Label(text=f"{item.pet_name} — {item.clinic_name}",
                                  color=TEXT_COLOR, bold=True, font_size="18sp"))
            for line in (f"Appointment: {item.appointment_date} at {item.appointment_time}",
                         f"Reason: {item.reason}",
                         f"Remind me: {item.reminder_datetime}",
                         f"Notes: {item.notes or 'None'}"):
                card.add_widget(Label(text=line, color=MUTED_TEXT))
            buttons = BoxLayout(size_hint_y=None, height=38, spacing=8)
            edit, delete = BrownButton(text="Edit"), BrownButton(
                text="Delete", background_color=ERROR)
            edit.bind(on_release=lambda *_args, r=item: self.open_form(r))
            delete.bind(on_release=lambda *_args, r=item: self.confirm_delete(r))
            buttons.add_widget(edit)
            buttons.add_widget(delete)
            card.add_widget(buttons)
            self.record_list.add_widget(card)

    def open_form(self, record=None):
        rows = get_all_appointments()
        self.appointments = {
            f"{row['pet_name']} — {row['appointment_date']} {row['appointment_time']} — {row['clinic_name']} (ID {row['appointment_id']})":
                row["appointment_id"] for row in rows
        }
        if not self.appointments and record is None:
            self.message("Add a vet appointment before creating a reminder.")
            return

        form = BoxLayout(orientation="vertical", padding=12, spacing=8)
        fields = {}
        if record:
            selected_label = next((label for label, aid in self.appointments.items()
                                   if aid == record.appointment_id), None)
            if selected_label is None:
                self.message("The linked appointment could not be found.")
                return
            appointment_spinner = Spinner(text=selected_label,
                                          values=[selected_label],
                                          size_hint_y=None, height=42,
                                          disabled=True)
        else:
            appointment_spinner = Spinner(text="Select an appointment",
                                          values=list(self.appointments),
                                          size_hint_y=None, height=42)
        form.add_widget(Label(text="Appointment", color=TEXT_COLOR))
        form.add_widget(appointment_spinner)
        form.add_widget(Label(text="Reminder date and time (YYYY-MM-DD HH:MM)",
                              color=TEXT_COLOR))
        fields["reminder_datetime"] = TextInput(
            text=record.reminder_datetime if record else "",
            multiline=False, size_hint_y=None, height=42)
        form.add_widget(fields["reminder_datetime"])
        form.add_widget(Label(text="Optional notes", color=TEXT_COLOR))
        fields["notes"] = TextInput(text=(record.notes or "") if record else "",
                                    multiline=True, size_hint_y=None, height=65)
        form.add_widget(fields["notes"])
        error = Label(text="", color=ERROR, size_hint_y=None, height=35)
        form.add_widget(error)
        buttons = BoxLayout(size_hint_y=None, height=42, spacing=8)
        save, cancel = BrownButton(text="Save"), BrownButton(text="Cancel")
        buttons.add_widget(save)
        buttons.add_widget(cancel)
        form.add_widget(buttons)
        popup = Popup(title="Edit Reminder" if record else "Add Reminder",
                      content=form, size_hint=(0.86, 0.72), auto_dismiss=False)

        def save_record(*_):
            appointment_id = (record.appointment_id if record
                              else self.appointments.get(appointment_spinner.text))
            if appointment_id is None:
                error.text = "Please select an appointment."
                return
            data = {"appointment_id": appointment_id,
                    "reminder_datetime": fields["reminder_datetime"].text.strip(),
                    "notes": fields["notes"].text.strip()}
            try:
                if record:
                    self.service.edit(record.reminder_id,
                                      reminder_datetime=data["reminder_datetime"],
                                      notes=data["notes"])
                else:
                    self.service.add(**data)
                popup.dismiss()
                self.refresh_records()
            except (ValueError, TypeError) as exc:
                error.text = str(exc)
        save.bind(on_release=save_record)
        cancel.bind(on_release=popup.dismiss)
        popup.open()

    def confirm_delete(self, record):
        content = BoxLayout(orientation="vertical", padding=12, spacing=10)
        content.add_widget(Label(text="Delete this reminder?"))
        buttons = BoxLayout(size_hint_y=None, height=42, spacing=8)
        popup = Popup(title="Confirm Delete", content=content, size_hint=(0.7, 0.35))
        yes, no = BrownButton(text="Delete"), BrownButton(text="Cancel")
        yes.bind(on_release=lambda *_: self._delete(record.reminder_id, popup))
        no.bind(on_release=popup.dismiss)
        buttons.add_widget(yes)
        buttons.add_widget(no)
        content.add_widget(buttons)
        popup.open()

    def _delete(self, reminder_id, popup):
        popup.dismiss()
        try:
            self.service.remove(reminder_id)
            self.refresh_records()
        except ValueError as exc:
            self.message(str(exc))

    def message(self, message):
        Popup(title="PetPal AI", content=Label(text=str(message)),
              size_hint=(0.7, 0.35)).open()
