from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from screens.base_pet_screen import BasePetRecordScreen
from services.feeding_service import FeedingService
from utils.theme import (
    DARK_BROWN,
    ERROR,
    MUTED_TEXT,
    TEXT_COLOR,
    WHITE,
)
from utils.widgets import BrownButton, ColoredBox


class FeedingScreen(BasePetRecordScreen):
    """Manage a pet's daily feeding schedule."""

    screen_title = "Feeding Schedule"
    screen_subtitle = (
        "Track meal times, food types, and portions in chronological order"
    )

    def __init__(self, **kwargs):
        self.service = FeedingService()
        super().__init__(**kwargs)

    def build_action_bar(self, action_bar):
        add_button = BrownButton(text="+ Add Meal")
        add_button.bind(on_release=lambda *_: self.open_form())

        summary_button = BrownButton(
            text="AI Routine Summary",
            background_color=DARK_BROWN,
        )
        summary_button.bind(on_release=lambda *_: self.show_ai_summary())

        action_bar.add_widget(add_button)
        action_bar.add_widget(summary_button)

    def refresh_records(self):
        """Display scheduled meals in time order for the selected pet."""

        self.record_list.clear_widgets()

        if self.selected_pet_id is None:
            self.show_empty("Please select or register a pet first.")
            return

        schedules = self.service.list_feedings(self.selected_pet_id)

        if not schedules:
            self.show_empty(
                "No feeding schedule yet for this pet. "
                "Add the first meal to build a daily routine!",
                cta_text="+ Add First Meal",
                cta_callback=self.open_form,
            )
            return

        for schedule in schedules:
            self.record_list.add_widget(self.create_card(schedule))

    def create_card(self, schedule):
        """Create a display card for a scheduled meal."""

        card = ColoredBox(
            bg_color=WHITE,
            rounded=True,
            orientation="vertical",
            padding=14,
            spacing=6,
            size_hint_y=None,
            height=195 if schedule.notes else 165,
        )

        card.add_widget(Label(
            text=f"{schedule.meal_name} — {schedule.formatted_time()}",
            bold=True,
            font_size="21sp",
            color=TEXT_COLOR,
        ))

        card.add_widget(Label(
            text=(
                f"Food: {schedule.food_type}  |  "
                f"Portion: {schedule.formatted_portion()}"
            ),
            color=TEXT_COLOR,
        ))

        if schedule.notes:
            card.add_widget(Label(
                text=f"Notes: {schedule.notes}",
                color=MUTED_TEXT,
                shorten=True,
                shorten_from="right",
            ))

        buttons = BoxLayout(
            spacing=10,
            size_hint_y=None,
            height=40,
        )

        edit_button = BrownButton(text="Edit")
        edit_button.bind(on_release=lambda *_: self.open_form(schedule))

        delete_button = BrownButton(
            text="Delete",
            background_color=ERROR,
        )
        delete_button.bind(
            on_release=lambda *_: self.confirm_delete_dialog(
                f"{schedule.meal_name} ({schedule.formatted_time()})",
                lambda: self.service.remove_feeding(schedule.feeding_id),
            )
        )

        buttons.add_widget(edit_button)
        buttons.add_widget(delete_button)
        card.add_widget(buttons)

        return card

    def open_form(self, schedule=None):
        """Open the add or edit meal form."""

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

        field_specs = [
            ("meal_name", "Meal name *", "e.g., Breakfast, Dinner"),
            ("feeding_time", "Feeding time *", "e.g., 8:00 AM or 08:00"),
            ("food_type", "Food type *", "e.g., dry food, wet food"),
            ("portion_size", "Portion size *", "e.g., 0.5 or 1/2"),
            ("portion_unit", "Unit *", "e.g., cup, grams, oz, can"),
            ("notes", "Notes (optional)", "Any special feeding notes"),
        ]

        fields = {}
        for field_name, label_text, hint in field_specs:
            input_layout.add_widget(Label(
                text=label_text,
                size_hint_y=None,
                height=24,
            ))

            value = ""
            if schedule:
                if field_name == "feeding_time":
                    value = schedule.formatted_time()
                elif field_name == "portion_size":
                    value = f"{schedule.portion_size:g}"
                else:
                    value = getattr(schedule, field_name) or ""

            widget = TextInput(
                text=value,
                hint_text=hint,
                multiline=False,
                size_hint_y=None,
                height=40,
            )
            fields[field_name] = widget
            input_layout.add_widget(widget)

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
            title="Edit Meal" if schedule else "Add Meal",
            content=form,
            size_hint=(0.85, 0.92),
            auto_dismiss=False,
        )

        def save_entry(*_):
            data = {
                key: widget.text.strip()
                for key, widget in fields.items()
            }

            try:
                if schedule:
                    self.service.edit_feeding(schedule.feeding_id, **data)
                else:
                    self.service.register_feeding(pet_id=pet_id, **data)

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

    def show_ai_summary(self):
        """Display a plain-language AI summary of the saved feeding routine."""

        if self.selected_pet_id is None:
            self.show_message("Please select a pet first.")
            return

        summary = self.ai_service.feeding_summary(self.selected_pet_id)
        self.show_text_popup("AI Feeding Routine Summary", summary)
