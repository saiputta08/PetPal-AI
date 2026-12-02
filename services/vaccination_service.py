import sqlite3

from models.vaccination import Vaccination
from database.vaccination_repository import (
    add_vaccination,
    get_vaccinations_by_pet,
    get_vaccination_by_id,
    update_vaccination,
    delete_vaccination
)


class VaccinationService:
    """Handles vaccination management business logic."""

    @staticmethod
    def prepare_vaccination(data):
        """Clean and validate vaccination information."""

        data = dict(data)

        data["vaccine_name"] = (
            data.get("vaccine_name") or ""
        ).strip()

        for field in ("next_due_date", "notes"):
            data[field] = (
                data.get(field) or ""
            ).strip() or None

        vaccination = Vaccination(**data)
        vaccination.validate()

        return vaccination

    def register_vaccination(self, **data):
        """Register a new vaccination."""

        data.pop("vaccination_id", None)

        vaccination = self.prepare_vaccination(data)

        try:
            add_vaccination(vaccination)
        except sqlite3.IntegrityError as error:
            raise ValueError(
                "Unable to save vaccination."
            ) from error

        return vaccination

    def list_vaccinations(self, pet_id):
        """Return vaccinations for a selected pet."""

        return get_vaccinations_by_pet(pet_id)

    def find_vaccination(self, vaccination_id):
        """Find a vaccination by ID."""

        vaccination = get_vaccination_by_id(
            vaccination_id
        )

        if vaccination is None:
            raise ValueError("Vaccination not found.")

        return vaccination

    def edit_vaccination(self, vaccination_id, **changes):
        """Update an existing vaccination."""

        vaccination = self.find_vaccination(
            vaccination_id
        )

        data = vars(vaccination).copy()
        changes.pop("pet_id", None)
        changes.pop("vaccination_id", None)
        data.update(changes)

        updated = self.prepare_vaccination(data)

        if not update_vaccination(updated):
            raise ValueError("Unable to update vaccination.")

        return updated

    def remove_vaccination(self, vaccination_id):
        """Remove a vaccination record."""

        if not delete_vaccination(vaccination_id):
            raise ValueError("Vaccination not found.")

        return True