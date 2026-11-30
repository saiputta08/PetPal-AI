import sqlite3

from models.pet import Pet
from database.pet_repository import (
    add_pet,
    get_all_pets,
    get_pet_by_id,
    update_pet,
    delete_pet
)


class PetService:
    """Handles pet management business logic."""

    @staticmethod
    def prepare_pet(data):
        """Clean and validate pet information."""

        data = dict(data)

        for field in ("name", "species", "breed"):
            data[field] = (data.get(field) or "").strip()

        for field in (
            "color", "photo_path",
            "microchip_number", "notes"
        ):
            data[field] = (data.get(field) or "").strip() or None

        try:
            data["weight_kg"] = float(data.get("weight_kg"))
        except (ValueError, TypeError):
            raise ValueError("Enter a valid numeric weight.")

        if data.get("sterilization_status", "Unknown") not in (
            "Spayed", "Neutered", "Intact", "Unknown"
        ):
            raise ValueError("Invalid sterilization status.")

        if data.get("activity_level", "Unknown") not in (
            "Low", "Moderate", "High", "Unknown"
        ):
            raise ValueError("Invalid activity level.")

        if data.get("is_dob_estimated", 0) not in (0, 1):
            raise ValueError("Invalid estimated DOB value.")

        return Pet(**data)

    def register_pet(self, **data):
        """Validate and register a new pet."""

        data.pop("pet_id", None)
        pet = self.prepare_pet(data)

        try:
            add_pet(pet)
        except sqlite3.IntegrityError as error:
            if "Pets.microchip_number" in str(error):
                raise ValueError(
                    "This microchip number is already registered."
                ) from error
            raise ValueError("Unable to register pet.") from error

        return pet

    def list_pets(self):
        """Return all registered pets."""

        return get_all_pets()

    def find_pet(self, pet_id):
        """Find a pet by its ID."""

        pet = get_pet_by_id(pet_id)

        if pet is None:
            raise ValueError("Pet not found.")

        return pet

    def edit_pet(self, pet_id, **changes):
        """Update an existing pet."""

        pet = self.find_pet(pet_id)

        data = vars(pet).copy()
        data.update(changes)
        data["pet_id"] = pet_id

        updated_pet = self.prepare_pet(data)

        try:
            if not update_pet(updated_pet):
                raise ValueError("Pet not found.")
        except sqlite3.IntegrityError as error:
            if "Pets.microchip_number" in str(error):
                raise ValueError(
                    "This microchip number is already registered."
                ) from error
            raise ValueError("Unable to update pet.") from error

        return updated_pet

    def remove_pet(self, pet_id):
        """Remove an existing pet."""

        try:
            if not delete_pet(pet_id):
                raise ValueError("Pet not found.")
        except sqlite3.IntegrityError as error:
            raise ValueError(
                "Cannot remove a pet with related records."
            ) from error

        return True
