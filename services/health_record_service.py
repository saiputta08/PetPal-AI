import sqlite3

from database.health_record_repository import (
    add_health_record,
    delete_health_record,
    get_health_record_by_id,
    get_health_records_by_pet,
    update_health_record,
)
from models.health_record import HealthRecord


class HealthRecordService:
    """Handles health record management business logic."""

    @staticmethod
    def prepare_record(data):
        """Clean and validate health record information."""

        data = dict(data)

        for field in ("category", "record_date", "title"):
            value = data.get(field)
            data[field] = value.strip() if isinstance(value, str) else ""

        data["notes"] = (data.get("notes") or "").strip() or None

        record = HealthRecord(**data)
        record.validate()

        return record

    def register_record(self, **data):
        """Register a new health record."""

        data.pop("record_id", None)
        record = self.prepare_record(data)

        try:
            add_health_record(record)
        except sqlite3.IntegrityError as error:
            raise ValueError("Unable to save health record.") from error

        return record

    def list_records(self, pet_id):
        """Return health records for a selected pet, most recent first."""

        return get_health_records_by_pet(pet_id)

    def find_record(self, record_id):
        """Find a health record by ID."""

        record = get_health_record_by_id(record_id)
        if record is None:
            raise ValueError("Health record not found.")

        return record

    def edit_record(self, record_id, **changes):
        """Update an existing health record."""

        record = self.find_record(record_id)

        data = vars(record).copy()
        changes.pop("pet_id", None)
        changes.pop("record_id", None)
        data.update(changes)

        updated = self.prepare_record(data)

        if not update_health_record(updated):
            raise ValueError("Unable to update health record.")

        return updated

    def remove_record(self, record_id):
        """Delete a health record."""

        if not delete_health_record(record_id):
            raise ValueError("Health record not found.")

        return True
