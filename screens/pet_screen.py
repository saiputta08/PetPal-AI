from pathlib import Path

from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.checkbox import CheckBox
from kivy.uix.popup import Popup
from kivy.uix.image import Image
from kivy.uix.filechooser import FileChooserListView

from services.pet_service import PetService
from utils.widgets import ColoredBox, BrownButton
from utils.theme import (
    WHITE, BACKGROUND, BEIGE, TEXT_COLOR,
    MUTED_TEXT, DARK_BROWN, ERROR
)


class PetScreen(Screen):
    """Manage registered pet profiles."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.service = PetService()

        layout = ColoredBox(
            bg_color=BACKGROUND,
            orientation="vertical",
            padding=20,
            spacing=15
        )

        header = BoxLayout(
            size_hint_y=None,
            height=55,
            spacing=10
        )

        header.add_widget(Label(
            text="My Pets",
            font_size="30sp",
            bold=True,
            color=TEXT_COLOR
        ))

        add_button = BrownButton(
            text="+ Add Pet",
            size_hint_x=None,
            width=150
        )

        add_button.bind(
            on_release=lambda *_: self.open_form()
        )

        header.add_widget(add_button)
        layout.add_widget(header)

        layout.add_widget(Label(
            text="Manage your furry friends",
            color=MUTED_TEXT,
            font_size="16sp",
            size_hint_y=None,
            height=35
        ))

        scroll = ScrollView()

        self.pet_list = GridLayout(
            cols=1,
            spacing=12,
            size_hint_y=None
        )

        self.pet_list.bind(
            minimum_height=self.pet_list.setter("height")
        )

        scroll.add_widget(self.pet_list)
        layout.add_widget(scroll)

        self.add_widget(layout)

    def on_pre_enter(self, *args):
        self.refresh_pets()

    def refresh_pets(self):
        """Display all pets from the database."""

        self.pet_list.clear_widgets()
        pets = self.service.list_pets()

        if not pets:
            self.pet_list.add_widget(Label(
                text="No pets registered yet. Click Add Pet!",
                color=MUTED_TEXT,
                size_hint_y=None,
                height=100
            ))
            return

        for pet in pets:
            self.pet_list.add_widget(
                self.create_pet_card(pet)
            )

    def create_pet_card(self, pet):
        """Create an individual pet profile card."""

        card = ColoredBox(
            bg_color=WHITE,
            rounded=True,
            orientation="horizontal",
            padding=15,
            spacing=15,
            size_hint_y=None,
            height=165
        )

        photo = ColoredBox(
            bg_color=DARK_BROWN,
            rounded=True,
            padding=10,
            size_hint_x=None,
            width=110
        )

        source = (
            pet.photo_path
            if pet.photo_path and Path(pet.photo_path).is_file()
            else str(
                Path(__file__).resolve().parent.parent
                / "assets" / "paw_logo.png"
            )
        )

        photo.add_widget(Image(source=source))
        card.add_widget(photo)

        details = BoxLayout(
            orientation="vertical",
            spacing=5
        )

        details.add_widget(Label(
            text=pet.name,
            font_size="23sp",
            bold=True,
            color=TEXT_COLOR
        ))

        details.add_widget(Label(
            text=f"{pet.species} | {pet.breed}",
            color=TEXT_COLOR
        ))

        details.add_widget(Label(
            text=(
                f"{pet.gender} | "
                f"{pet.calculate_age()} years | "
                f"{pet.weight_kg:g} kg"
            ),
            color=MUTED_TEXT
        ))

        actions = BoxLayout(
            spacing=8,
            size_hint_y=None,
            height=38
        )

        view = BrownButton(text="View")
        edit = BrownButton(text="Edit")
        delete = BrownButton(
            text="Delete",
            background_color=ERROR
        )

        view.bind(
            on_release=lambda *_: self.view_pet(pet.pet_id)
        )

        edit.bind(
            on_release=lambda *_: self.open_form(pet.pet_id)
        )

        delete.bind(
            on_release=lambda *_: self.confirm_delete(pet.pet_id)
        )

        for button in (view, edit, delete):
            actions.add_widget(button)

        details.add_widget(actions)
        card.add_widget(details)

        return card

    def show_message(self, title, message):
        """Display an information or error message."""

        layout = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        label = Label(text=str(message))

        label.bind(
            size=lambda widget, size:
            setattr(widget, "text_size", size)
        )

        label.halign = "center"
        label.valign = "middle"

        layout.add_widget(label)

        close = BrownButton(
            text="Close",
            size_hint_y=None,
            height=45
        )

        layout.add_widget(close)

        popup = Popup(
            title=title,
            content=layout,
            size_hint=(0.65, 0.4)
        )

        close.bind(on_release=popup.dismiss)
        popup.open()

    def choose_photo(self, field):
        """Allow the user to select a pet photograph."""

        layout = BoxLayout(
            orientation="vertical",
            spacing=10,
            padding=10
        )

        chooser = FileChooserListView(
            path=str(Path.home()),
            filters=["*.png", "*.jpg", "*.jpeg"]
        )

        layout.add_widget(chooser)

        select = BrownButton(
            text="Select Photo",
            size_hint_y=None,
            height=45
        )

        layout.add_widget(select)

        popup = Popup(
            title="Choose Pet Photograph",
            content=layout,
            size_hint=(0.85, 0.85)
        )

        def select_file(*args):
            if chooser.selection:
                selected = Path(chooser.selection[0])
                if selected.is_file():
                    field.text = str(selected)
                    popup.dismiss()

        select.bind(on_release=select_file)
        popup.open()

    def open_form(self, pet_id=None):
        """Open the registration or editing form."""

        pet = (
            self.service.find_pet(pet_id)
            if pet_id is not None
            else None
        )

        layout = ColoredBox(
            bg_color=BACKGROUND,
            orientation="vertical",
            padding=15,
            spacing=10
        )

        scroll = ScrollView()

        form = GridLayout(
            cols=2,
            spacing=10,
            size_hint_y=None
        )

        form.bind(
            minimum_height=form.setter("height")
        )

        fields = {}

        specifications = [
            ("name", "Pet Name *", ""),
            ("species", "Species *", ""),
            ("breed", "Breed *", ""),
            ("date_of_birth", "DOB * (YYYY-MM-DD)", ""),
            ("gender", "Gender *", "Unknown"),
            ("weight_kg", "Weight in kg *", ""),
            ("color", "Color", ""),
            ("photo_path", "Photograph", ""),
            ("microchip_number", "Microchip Number", ""),
            ("sterilization_status", "Sterilization", "Unknown"),
            ("is_dob_estimated", "Estimated DOB", 0),
            ("activity_level", "Activity Level", "Unknown"),
            ("notes", "Notes", "")
        ]

        dropdowns = {
            "gender": ("Male", "Female", "Unknown"),
            "sterilization_status": (
                "Spayed", "Neutered", "Intact", "Unknown"
            ),
            "activity_level": (
                "Low", "Moderate", "High", "Unknown"
            )
        }

        for key, title, default in specifications:

            value = getattr(pet, key) if pet else default

            height = 90 if key == "notes" else 45

            form.add_widget(Label(
                text=title,
                color=TEXT_COLOR,
                size_hint_y=None,
                height=height
            ))

            if key in dropdowns:
                field = Spinner(
                    text=str(value),
                    values=dropdowns[key],
                    background_normal="",
                    background_color=DARK_BROWN,
                    size_hint_y=None,
                    height=height
                )

            elif key == "is_dob_estimated":
                field = CheckBox(
                    active=bool(value),
                    color=DARK_BROWN,
                    size_hint_y=None,
                    height=height
                )

            else:
                field = TextInput(
                    text="" if value is None else str(value),
                    multiline=(key == "notes"),
                    size_hint_y=None,
                    height=height,
                    font_size="15sp"
                )

            fields[key] = field

            if key == "photo_path":
                photo_row = BoxLayout(
                    spacing=5,
                    size_hint_y=None,
                    height=height
                )

                browse = BrownButton(
                    text="Browse",
                    size_hint_x=None,
                    width=80
                )

                browse.bind(
                    on_release=lambda _, f=field:
                    self.choose_photo(f)
                )

                photo_row.add_widget(field)
                photo_row.add_widget(browse)
                form.add_widget(photo_row)

            else:
                form.add_widget(field)

        scroll.add_widget(form)
        layout.add_widget(scroll)

        actions = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=45
        )

        save = BrownButton(text="Save Pet")
        cancel = BrownButton(text="Cancel")

        actions.add_widget(save)
        actions.add_widget(cancel)
        layout.add_widget(actions)

        popup = Popup(
            title="Edit Pet" if pet else "Register New Pet",
            content=layout,
            size_hint=(0.85, 0.9),
            auto_dismiss=False
        )

        def save_pet(*args):
            data = {}

            for key, field in fields.items():
                if key == "is_dob_estimated":
                    data[key] = int(field.active)
                else:
                    data[key] = field.text.strip()

            try:
                if pet_id is None:
                    self.service.register_pet(**data)
                else:
                    self.service.edit_pet(pet_id, **data)

            except (ValueError, TypeError) as error:
                self.show_message("Invalid Information", error)
                return

            popup.dismiss()
            self.refresh_pets()
            self.show_message(
                "Success",
                "Pet profile saved successfully."
            )

        save.bind(on_release=save_pet)
        cancel.bind(on_release=popup.dismiss)

        popup.open()

    def view_pet(self, pet_id):
        """Display complete pet information."""

        pet = self.service.find_pet(pet_id)

        details = (
            f"Name: {pet.name}\n"
            f"Species: {pet.species}\n"
            f"Breed: {pet.breed}\n"
            f"Date of birth: {pet.date_of_birth}\n"
            f"Estimated DOB: {'Yes' if pet.is_dob_estimated else 'No'}\n"
            f"Age: {pet.calculate_age()} years\n"
            f"Gender: {pet.gender}\n"
            f"Weight: {pet.weight_kg:g} kg\n"
            f"Color: {pet.color or 'Not provided'}\n"
            f"Microchip: {pet.microchip_number or 'Not provided'}\n"
            f"Sterilization: {pet.sterilization_status}\n"
            f"Activity: {pet.activity_level}\n"
            f"Notes: {pet.notes or 'None'}"
        )

        layout = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        scroll = ScrollView()

        label = Label(
            text=details,
            size_hint_y=None,
            halign="left",
            valign="top"
        )

        label.bind(
            width=lambda widget, width:
            setattr(widget, "text_size", (width, None))
        )

        label.bind(
            texture_size=lambda widget, size:
            setattr(widget, "height", size[1])
        )

        scroll.add_widget(label)
        layout.add_widget(scroll)

        close = BrownButton(
            text="Close",
            size_hint_y=None,
            height=45
        )

        layout.add_widget(close)

        popup = Popup(
            title="Pet Profile",
            content=layout,
            size_hint=(0.75, 0.8)
        )

        close.bind(on_release=popup.dismiss)
        popup.open()

    def confirm_delete(self, pet_id):
        """Request confirmation before deleting a pet."""

        pet = self.service.find_pet(pet_id)

        layout = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        layout.add_widget(Label(
            text=f"Are you sure you want to delete {pet.name}?"
        ))

        actions = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=45
        )

        delete = BrownButton(
            text="Delete",
            background_color=ERROR
        )

        cancel = BrownButton(text="Cancel")

        actions.add_widget(delete)
        actions.add_widget(cancel)
        layout.add_widget(actions)

        popup = Popup(
            title="Confirm Deletion",
            content=layout,
            size_hint=(0.7, 0.35),
            auto_dismiss=False
        )

        def remove(*args):
            try:
                self.service.remove_pet(pet_id)
            except ValueError as error:
                popup.dismiss()
                self.show_message("Error", error)
                return

            popup.dismiss()
            self.refresh_pets()
            self.show_message(
                "Success",
                "Pet deleted successfully."
            )

        delete.bind(on_release=remove)
        cancel.bind(on_release=popup.dismiss)

        popup.open()
