import sqlite3

from models.reminder import Reminder
from database.reminder_repository import (
    add_reminder, get_reminders, get_reminder_by_id,
    update_reminder, delete_reminder
)


class ReminderService:
    """Validates and manages in-app appointment reminders."""

    @staticmethod
    def prepare(data):
        data = dict(data)
        data["notes"] = (data.get("notes") or "").strip() or None
        item = Reminder(**data)
        item.validate()
        return item

    def add(self, **data):
        data.pop("reminder_id", None)
        item = self.prepare(data)
        try:
            add_reminder(item)
        except sqlite3.IntegrityError as error:
            raise ValueError(
                "This appointment already has a reminder, or the appointment no longer exists."
            ) from error
        return item

    def list_all(self):
        return get_reminders()

    def find(self, reminder_id):
        item = get_reminder_by_id(reminder_id)
        if item is None:
            raise ValueError("Reminder not found.")
        return item

    def edit(self, reminder_id, **changes):
        item = self.find(reminder_id)
        data = vars(item).copy()
        # Joined display fields are not columns in Reminders.
        for field in ("pet_name", "appointment_date", "appointment_time",
                      "clinic_name", "reason"):
            data.pop(field, None)
        changes.pop("reminder_id", None)
        changes.pop("appointment_id", None)
        data.update(changes)
        updated = self.prepare(data)
        updated.reminder_id = reminder_id
        if not update_reminder(updated):
            raise ValueError("Unable to update reminder.")
        return updated

    def remove(self, reminder_id):
        if not delete_reminder(reminder_id):
            raise ValueError("Reminder not found.")
        return True
