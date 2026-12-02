from datetime import date
import math


class Pet:
    """Represents a pet registered in PetPal AI."""

    def __init__(
        self, name, species, breed, date_of_birth,
        gender, weight_kg, color=None,
        photo_path=None, microchip_number=None,
        sterilization_status="Unknown",
        is_dob_estimated=0,
        activity_level="Unknown",
        notes=None, pet_id=None
    ):
        self.pet_id = pet_id
        self.name = name
        self.species = species
        self.breed = breed
        self.date_of_birth = date_of_birth
        self.gender = gender
        self.weight_kg = float(weight_kg)
        self.color = color
        self.photo_path = photo_path
        self.microchip_number = microchip_number
        self.sterilization_status = sterilization_status
        self.is_dob_estimated = is_dob_estimated
        self.activity_level = activity_level
        self.notes = notes

        self.validate()

    def validate(self):
        """Validate essential pet information."""

        if not all(
            value.strip()
            for value in (self.name, self.species, self.breed)
        ):
            raise ValueError("Name, species and breed are required.")

        dob = date.fromisoformat(self.date_of_birth)

        if dob.isoformat() != self.date_of_birth:
            raise ValueError("Use YYYY-MM-DD for date of birth.")

        if dob > date.today():
            raise ValueError("Date of birth cannot be in the future.")

        if not math.isfinite(self.weight_kg) or self.weight_kg <= 0:
            raise ValueError("Weight must be a positive number.")

        if self.gender not in ("Male", "Female", "Unknown"):
            raise ValueError("Invalid gender.")

    def calculate_age(self):
        """Calculate the pet's age in completed years."""

        dob = date.fromisoformat(self.date_of_birth)
        today = date.today()

        return today.year - dob.year - (
            (today.month, today.day) < (dob.month, dob.day)
        )

    def get_details(self):
        """Return a summary of the pet."""

        return {
            "name": self.name,
            "species": self.species,
            "breed": self.breed,
            "age": self.calculate_age(),
            "gender": self.gender,
            "weight_kg": self.weight_kg
        }

    def __str__(self):
        return f"{self.name} - {self.breed} ({self.species})"