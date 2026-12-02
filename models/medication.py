from datetime import date


class Medication:
    """Represents a pet medication record."""

    def __init__(self, pet_id, medication_name,
                 dosage, frequency, start_date,
                 end_date=None, notes=None,
                 medication_id=None):

        self.medication_id = medication_id
        self.pet_id = pet_id
        self.medication_name = medication_name
        self.dosage = dosage
        self.frequency = frequency
        self.start_date = start_date
        self.end_date = end_date
        self.notes = notes

    def validate(self):
        """Validate medication information."""

        if not self.pet_id:
            raise ValueError("Please select a pet.")

        if not self.medication_name or not self.medication_name.strip():
            raise ValueError("Medication name is required.")

        if not self.dosage or not self.dosage.strip():
            raise ValueError("Dosage is required.")

        if not self.frequency or not self.frequency.strip():
            raise ValueError("Frequency is required.")

        try:
            start = date.fromisoformat(self.start_date)
        except (ValueError, TypeError):
            raise ValueError("Use date format YYYY-MM-DD.")

        if self.end_date:
            try:
                end = date.fromisoformat(self.end_date)
            except (ValueError, TypeError):
                raise ValueError("Enter a valid end date.")

            if end < start:
                raise ValueError(
                    "End date cannot be before start date."
                )

    def get_status(self):
        """Return medication schedule status."""

        today = date.today()
        start = date.fromisoformat(self.start_date)

        if start > today:
            return "Scheduled"

        if self.end_date:
            end = date.fromisoformat(self.end_date)

            if end < today:
                return "Ended"

        return "Active"

    def __str__(self):
        return f"{self.medication_name} - {self.dosage}"