from datetime import datetime


class Reminder:
    """An in-app reminder linked to a saved appointment."""

    def __init__(self, appointment_id, reminder_datetime, notes=None,
                 reminder_id=None, pet_name=None, appointment_date=None,
                 appointment_time=None, clinic_name=None, reason=None):
        self.reminder_id = reminder_id
        self.appointment_id = appointment_id
        self.reminder_datetime = reminder_datetime
        self.notes = notes
        # Optional display fields populated by repository joins.
        self.pet_name = pet_name
        self.appointment_date = appointment_date
        self.appointment_time = appointment_time
        self.clinic_name = clinic_name
        self.reason = reason

    def validate(self):
        if not self.appointment_id:
            raise ValueError("Please select an appointment.")
        try:
            datetime.fromisoformat(self.reminder_datetime)
        except (ValueError, TypeError):
            raise ValueError(
                "Enter a valid reminder date and time (YYYY-MM-DD HH:MM)."
            )

    def __str__(self):
        return f"Reminder: {self.reminder_datetime}"
