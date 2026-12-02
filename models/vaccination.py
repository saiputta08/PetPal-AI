from datetime import date


class Vaccination:
    """Represents a pet vaccination record."""

    def __init__(self, pet_id, vaccine_name,
                 date_administered, next_due_date=None,
                 notes=None, vaccination_id=None):

        self.vaccination_id = vaccination_id
        self.pet_id = pet_id
        self.vaccine_name = vaccine_name
        self.date_administered = date_administered
        self.next_due_date = next_due_date
        self.notes = notes

    def validate(self):
        """Validate vaccination information."""

        if not self.pet_id:
            raise ValueError("Please select a pet.")

        if not self.vaccine_name or not self.vaccine_name.strip():
            raise ValueError("Vaccine name is required.")

        try:
            administered = date.fromisoformat(
                self.date_administered
            )
        except (ValueError, TypeError):
            raise ValueError("Use date format YYYY-MM-DD.")

        if self.next_due_date:
            try:
                due = date.fromisoformat(self.next_due_date)
            except (ValueError, TypeError):
                raise ValueError("Enter a valid next due date.")

            if due < administered:
                raise ValueError(
                    "Due date cannot be before vaccination date."
                )

    def get_status(self):
        """Return the vaccination due-date status."""

        if not self.next_due_date:
            return "No due date"

        due = date.fromisoformat(self.next_due_date)

        if due < date.today():
            return "Overdue"
        elif due == date.today():
            return "Due today"
        else:
            return "Upcoming"

    def __str__(self):
        return f"{self.vaccine_name} - {self.date_administered}"