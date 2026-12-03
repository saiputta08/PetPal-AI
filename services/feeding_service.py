import sqlite3

from database.feeding_repository import (
    add_feeding_schedule,
    delete_feeding_schedule,
    get_feeding_schedule_by_id,
    get_feeding_schedules_by_pet,
    update_feeding_schedule,
)
from models.feeding import FeedingSchedule


class FeedingService:
    """Handles feeding schedule management business logic."""

    @staticmethod
    def prepare_feeding(data):
        """Clean and validate feeding schedule information."""

        data = dict(data)

        for field in (
            "meal_name",
            "feeding_time",
            "food_type",
            "portion_unit",
        ):
            value = data.get(field)
            data[field] = value.strip() if isinstance(value, str) else ""

        data["notes"] = (data.get("notes") or "").strip() or None

        schedule = FeedingSchedule(**data)
        schedule.validate()

        return schedule

    def register_feeding(self, **data):
        """Add a new scheduled meal."""

        data.pop("feeding_id", None)
        schedule = self.prepare_feeding(data)

        try:
            add_feeding_schedule(schedule)
        except sqlite3.IntegrityError as error:
            raise ValueError("Unable to save feeding schedule.") from error

        return schedule

    def list_feedings(self, pet_id):
        """Return feeding schedules for a selected pet in time order."""

        return get_feeding_schedules_by_pet(pet_id)

    def find_feeding(self, feeding_id):
        """Find a feeding schedule entry by ID."""

        schedule = get_feeding_schedule_by_id(feeding_id)
        if schedule is None:
            raise ValueError("Feeding entry not found.")

        return schedule

    def edit_feeding(self, feeding_id, **changes):
        """Update an existing feeding schedule entry."""

        schedule = self.find_feeding(feeding_id)

        data = vars(schedule).copy()
        changes.pop("pet_id", None)
        changes.pop("feeding_id", None)
        data.update(changes)

        updated = self.prepare_feeding(data)

        if not update_feeding_schedule(updated):
            raise ValueError("Unable to update feeding schedule.")

        return updated

    def remove_feeding(self, feeding_id):
        """Delete a feeding schedule entry."""

        if not delete_feeding_schedule(feeding_id):
            raise ValueError("Feeding entry not found.")

        return True
