import sqlite3

from models.medication import Medication
from database.medication_repository import (
    add_medication,
    get_medications_by_pet,
    get_medication_by_id,
    update_medication,
    delete_medication
)


class MedicationService:
    """Handles medication management business logic."""

    @staticmethod
    def prepare_medication(data):
        """Clean and validate medication information."""

        data = dict(data)

        for field in (
            "medication_name", "dosage", "frequency"
        ):
            data[field] = (
                data.get(field) or ""
            ).strip()

        for field in ("end_date", "notes"):
            data[field] = (
                data.get(field) or ""
            ).strip() or None

        medication = Medication(**data)
        medication.validate()

        return medication

    def register_medication(self, **data):
        """Register a new medication."""

        data.pop("medication_id", None)

        medication = self.prepare_medication(data)

        try:
            add_medication(medication)
        except sqlite3.IntegrityError as error:
            raise ValueError(
                "Unable to save medication."
            ) from error

        return medication

    def list_medications(self, pet_id):
        """Return medications for a selected pet."""

        return get_medications_by_pet(pet_id)

    def find_medication(self, medication_id):
        """Find a medication by ID."""

        medication = get_medication_by_id(
            medication_id
        )

        if medication is None:
            raise ValueError("Medication not found.")

        return medication

    def edit_medication(self, medication_id, **changes):
        """Update an existing medication."""

        medication = self.find_medication(
            medication_id
        )

        data = vars(medication).copy()

        changes.pop("pet_id", None)
        changes.pop("medication_id", None)

        data.update(changes)

        updated = self.prepare_medication(data)

        if not update_medication(updated):
            raise ValueError("Unable to update medication.")

        return updated

    def remove_medication(self, medication_id):
        """Remove a medication record."""

        if not delete_medication(medication_id):
            raise ValueError("Medication not found.")

        return True